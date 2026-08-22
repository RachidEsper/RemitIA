from __future__ import annotations

import json
import re
import shutil
import threading
import unicodedata
import uuid
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

try:
    from rapidfuzz.fuzz import ratio as rapid_ratio
except ImportError:  # pragma: no cover - contractual fallback
    rapid_ratio = None

from .db import Database
from .errors import ApiError
from .models import (
    AnswerRequest,
    AssignRequest,
    CatalogView,
    ClaimView,
    Product,
    ReceptionView,
    ScanRequest,
)
from .qvac import QvacAdapter
from .settings import Settings


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:20]}"


def _normalized(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.lower())
    ascii_value = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", ascii_value).split())


def lexical_score(description: str, product: dict[str, Any]) -> float:
    left = _normalized(description)
    choices = [product["name"], *product.get("aliases", [])]
    scores: list[float] = []
    for choice in choices:
        right = _normalized(choice)
        if rapid_ratio is not None:
            scores.append(float(rapid_ratio(left, right)) / 100.0)
        else:
            scores.append(SequenceMatcher(None, left, right).ratio())
    return round(max(scores, default=0.0), 4)


def discrepancy(expected: int, counted: int) -> dict[str, Any]:
    delta = counted - expected
    if delta == 0:
        return {"type": "ok", "missing_quantity": 0, "over_quantity": 0}
    if delta < 0:
        return {"type": "missing", "missing_quantity": abs(delta), "over_quantity": 0}
    return {"type": "over", "missing_quantity": 0, "over_quantity": delta}


class ReceptionService:
    def __init__(self, settings: Settings, db: Database, qvac: QvacAdapter) -> None:
        self.settings = settings
        self.db = db
        self.qvac = qvac
        self._lock = threading.RLock()
        catalog = json.loads((settings.repo_root / "demo-data/catalog.json").read_text(encoding="utf-8"))
        self.catalog_id = catalog["catalog_id"]
        self.db.seed_products(catalog["products"])
        settings.upload_dir.mkdir(parents=True, exist_ok=True)

    def catalog(self) -> CatalogView:
        return CatalogView(catalog_id=self.catalog_id, products=[Product.model_validate(p) for p in self.db.products()])

    def _event(self, reception_id: str, event_type: str, actor: str, payload: dict[str, Any]) -> None:
        self.db.add_event({
            "id": _id("evt"), "reception_id": reception_id, "type": event_type,
            "created_at": _now(), "actor": actor, "payload": payload,
        })

    def _load(self, reception_id: str) -> dict[str, Any]:
        reception = self.db.get_reception(reception_id)
        if reception is None:
            raise ApiError("RECEPTION_NOT_FOUND", "La recepción no existe.", 404, False, "return_home")
        return reception

    def get(self, reception_id: str) -> ReceptionView:
        return ReceptionView.model_validate(self._load(reception_id))

    def events(self, reception_id: str) -> list[dict[str, Any]]:
        self._load(reception_id)
        return self.db.events(reception_id)

    def create(self, filename: str, mime_type: str, content: bytes) -> tuple[dict[str, Any], Path]:
        reception_id = _id("rec")
        trace_id = _id("trace")
        suffix = ".jpg" if mime_type == "image/jpeg" else ".png"
        path = self.settings.upload_dir / f"{reception_id}{suffix}"
        path.write_bytes(content)
        payload: dict[str, Any] = {
            "id": reception_id,
            "status": "processing_document",
            "created_at": _now(),
            "document": {
                "filename": Path(filename).name,
                "preview_url": f"/api/v1/receptions/{reception_id}/document",
                "provider_name": None, "remit_number": None, "ocr_quality": None, "warnings": [],
            },
            "lines": [], "unexpected_items": [],
            "summary": {"expected_lines": 0, "resolved_lines": 0, "units_expected": 0, "units_counted": 0, "missing_units": 0, "unexpected_units": 0},
            "claim": None, "latest_trace_id": trace_id,
        }
        self.db.save_reception(payload)
        self._event(reception_id, "document_uploaded", "human", {"filename": Path(filename).name, "mime_type": mime_type})
        return payload, path

    def shortlist(self, description: str) -> list[tuple[dict[str, Any], float]]:
        scored = [(product, lexical_score(description, product)) for product in self.db.products()]
        return sorted(scored, key=lambda item: (-item[1], item[0]["sku"]))[:5]

    async def process_document(self, reception_id: str, path: Path, mime_type: str) -> None:
        reception = self._load(reception_id)
        trace_id = reception["latest_trace_id"]
        try:
            extraction = await self.qvac.extract(path, mime_type, trace_id)
            if extraction.get("needs_retake"):
                raise ApiError(
                    "DOCUMENT_LOW_QUALITY", "No pude leer el documento con seguridad.", 422,
                    True, "take_another_photo", trace_id,
                    {"reasons": extraction.get("uncertainty_reasons", [])},
                )
            source_lines = extraction.get("lines")
            if not isinstance(source_lines, list) or not source_lines:
                raise ApiError("INVALID_MODEL_OUTPUT", "QVAC no devolvió líneas válidas.", 502, True, "retry", trace_id)

            match_input: list[dict[str, Any]] = []
            scores_by_source: dict[str, list[tuple[dict[str, Any], float]]] = {}
            for source in source_lines:
                quantity = source.get("expected_quantity")
                if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
                    source.setdefault("warnings", []).append("invalid_quantity")
                shortlist = self.shortlist(source.get("normalized_description") or source.get("raw_text", ""))
                scores_by_source[source["source_line_id"]] = shortlist
                match_input.append({
                    "source_line_id": source["source_line_id"],
                    "raw_text": source.get("raw_text", ""),
                    "normalized_description": source.get("normalized_description", ""),
                    "candidates": [
                        {"sku": p["sku"], "name": p["name"], "attributes": p.get("attributes", {})}
                        for p, _score in shortlist
                    ],
                })
            result = await self.qvac.match(match_input, trace_id)
            matches = {item.get("source_line_id"): item for item in result.get("matches", [])}
            if set(matches) != {line["source_line_id"] for line in source_lines}:
                raise ApiError("INVALID_MODEL_OUTPUT", "QVAC devolvió un matching incompleto.", 502, True, "retry", trace_id)

            lines: list[dict[str, Any]] = []
            for source in source_lines:
                source_id = source["source_line_id"]
                verdict = matches[source_id]
                if verdict.get("status") not in {"matched", "ambiguous", "unmatched"}:
                    raise ApiError("INVALID_MODEL_OUTPUT", "QVAC devolvió un estado de matching inválido.", 502, True, "retry", trace_id)
                shortlist = scores_by_source[source_id]
                candidate_skus = {product["sku"] for product, _ in shortlist}
                selected = verdict.get("selected_sku")
                if selected is not None and selected not in candidate_skus:
                    raise ApiError("INVALID_MODEL_OUTPUT", "QVAC devolvió un SKU fuera del shortlist.", 502, False, "assign_manually", trace_id)
                if (verdict["status"] == "matched" and selected is None) or (verdict["status"] != "matched" and selected is not None):
                    raise ApiError("INVALID_MODEL_OUTPUT", "QVAC devolvió una combinación inválida de veredicto y SKU.", 502, True, "retry", trace_id)
                top_score = shortlist[0][1] if shortlist else 0.0
                margin = top_score - shortlist[1][1] if len(shortlist) > 1 else top_score
                status = verdict["status"]
                if top_score < 0.60 or status == "unmatched":
                    status, selected = "unmatched", None
                elif status == "matched" and not (top_score >= 0.85 and margin >= 0.15):
                    status, selected = "ambiguous", None
                question = None
                if status == "ambiguous":
                    question_text = (verdict.get("question") or {}).get("text") or "¿Cuál de estos productos corresponde?"
                    question = {"question_id": _id("q"), "text": question_text, "answer_mode": "choice"}
                lines.append({
                    "line_id": _id("line"),
                    "source_text": source.get("raw_text", ""),
                    "normalized_description": source.get("normalized_description"),
                    "evidence": {"block_ids": source.get("evidence_block_ids", []), "confidence": source.get("confidence")},
                    "expected_quantity": source.get("expected_quantity") if isinstance(source.get("expected_quantity"), int) and source.get("expected_quantity") > 0 else None,
                    "unit": source.get("unit") or "unidad",
                    "match": {
                        "status": status, "selected_sku": selected, "score": top_score,
                        "candidates": [{"sku": p["sku"], "name": p["name"]} for p, _ in shortlist],
                        "question": question, "reason": verdict.get("reason"),
                    },
                    "counted_quantity": 0, "discrepancy": None,
                })
            document = extraction.get("document", {})
            reception["document"].update({
                "provider_name": (document.get("provider_name") or {}).get("value"),
                "remit_number": (document.get("remit_number") or {}).get("value"),
                "ocr_quality": (extraction.get("ocr") or {}).get("quality"),
                "warnings": [warning for line in source_lines for warning in line.get("warnings", [])],
            })
            reception["lines"] = lines
            reception["status"] = "needs_document_review"
            self._recalculate(reception)
            self.db.save_reception(reception)
            self._event(reception_id, "extraction_validated", "qvac", {"trace_id": trace_id, "line_count": len(lines)})
            self._advance_if_unblocked(reception)
        except ApiError as error:
            reception = self._load(reception_id)
            reception["status"] = "failed"
            reception["document"]["warnings"] = [error.code]
            reception["latest_trace_id"] = error.trace_id or trace_id
            self.db.save_reception(reception)
            self._event(reception_id, "processing_failed", "backend", error.envelope()["error"])
        except Exception as error:  # defensive boundary around local adapter output
            reception = self._load(reception_id)
            reception["status"] = "failed"
            reception["document"]["warnings"] = ["INVALID_MODEL_OUTPUT"]
            self.db.save_reception(reception)
            self._event(reception_id, "processing_failed", "backend", {"code": "INVALID_MODEL_OUTPUT", "trace_id": trace_id, "details": {"type": type(error).__name__}})

    def _advance_if_unblocked(self, reception: dict[str, Any]) -> None:
        blockers = [line for line in reception["lines"] if line["match"]["status"] in {"ambiguous", "unmatched"}]
        if reception["status"] == "needs_document_review" and not blockers:
            reception["status"] = "receiving"
            self._recalculate(reception)
            self.db.save_reception(reception)

    def _recalculate(self, reception: dict[str, Any]) -> None:
        resolved = [line for line in reception["lines"] if line["match"]["status"] == "matched"]
        calculate_delta = reception["status"] in {"receiving", "ready_to_claim", "closed"}
        for line in reception["lines"]:
            if calculate_delta and line["match"]["status"] == "matched" and line["expected_quantity"] is not None:
                line["discrepancy"] = discrepancy(line["expected_quantity"], line["counted_quantity"])
            elif not calculate_delta:
                line["discrepancy"] = None
        missing = sum((line.get("discrepancy") or {}).get("missing_quantity", 0) for line in resolved)
        unexpected = sum(item["counted_quantity"] for item in reception["unexpected_items"])
        reception["summary"] = {
            "expected_lines": len(reception["lines"]),
            "resolved_lines": len([line for line in reception["lines"] if line["match"]["status"] in {"matched", "unresolved"}]),
            "units_expected": sum(line["expected_quantity"] or 0 for line in resolved),
            "units_counted": sum(line["counted_quantity"] for line in resolved),
            "missing_units": missing if calculate_delta else 0,
            "unexpected_units": unexpected,
        }

    def answer(self, reception_id: str, request: AnswerRequest) -> ReceptionView:
        with self._lock:
            reception = self._load(reception_id)
            if reception["status"] != "needs_document_review":
                self._invalid_transition(reception, "answer")
            for line in reception["lines"]:
                question = line["match"].get("question")
                if question and question["question_id"] == request.question_id:
                    if line["match"]["status"] != "ambiguous":
                        raise ApiError("QUESTION_ALREADY_RESOLVED", "La pregunta ya fue resuelta.", 409, False, "refresh")
                    allowed = {candidate["sku"] for candidate in line["match"]["candidates"]}
                    if request.selected_sku not in allowed:
                        raise ApiError("INVALID_MODEL_OUTPUT", "El SKU elegido no pertenece a los candidatos.", 422, False, "choose_candidate")
                    line["match"].update({"status": "matched", "selected_sku": request.selected_sku, "question": None})
                    self._event(reception_id, "clarification_answered", "human", {"question_id": request.question_id, "selected_sku": request.selected_sku})
                    self._recalculate(reception)
                    self.db.save_reception(reception)
                    self._advance_if_unblocked(reception)
                    return self.get(reception_id)
            raise ApiError("QUESTION_ALREADY_RESOLVED", "La pregunta no existe o ya fue resuelta.", 409, False, "refresh")

    def assign(self, reception_id: str, line_id: str, request: AssignRequest) -> ReceptionView:
        with self._lock:
            reception = self._load(reception_id)
            if reception["status"] != "needs_document_review":
                self._invalid_transition(reception, "assign")
            line = next((item for item in reception["lines"] if item["line_id"] == line_id), None)
            if line is None or line["match"]["status"] not in {"ambiguous", "unmatched"}:
                raise ApiError("INVALID_STATE_TRANSITION", "La línea no admite asignación.", 409, False, "refresh")
            selected_sku: str | None = None
            if request.sku is not None:
                product = self.db.product(request.sku)
                if product is None:
                    raise ApiError("UNKNOWN_BARCODE", "El SKU no existe en el catálogo.", 404, False, "search_catalog")
                selected_sku = product["sku"]
            elif request.new_product is not None:
                product = {
                    "sku": request.new_product.sku, "barcode": None, "name": request.new_product.name,
                    "unit": line.get("unit") or "unidad", "aliases": [], "attributes": {},
                    "created_during_reception": True,
                }
                if not self.db.add_product(product):
                    raise ApiError("SKU_ALREADY_EXISTS", "El SKU ya existe.", 409, False, "choose_existing_sku")
                selected_sku = product["sku"]
                self._event(reception_id, "product_created", "human", {"sku": selected_sku, "name": product["name"]})
            else:
                line["match"].update({"status": "unresolved", "selected_sku": None, "question": None})
            if selected_sku is not None:
                line["match"].update({"status": "matched", "selected_sku": selected_sku, "question": None})
            self._event(reception_id, "line_assigned", "human", {"line_id": line_id, "selected_sku": selected_sku, "mark_unresolved": request.mark_unresolved is True})
            self._recalculate(reception)
            self.db.save_reception(reception)
            self._advance_if_unblocked(reception)
            return self.get(reception_id)

    def scan(self, reception_id: str, request: ScanRequest) -> ReceptionView:
        with self._lock:
            reception = self._load(reception_id)
            if reception["status"] != "receiving":
                self._invalid_transition(reception, "scan")
            product = self.db.product(request.barcode_or_sku)
            if product is None:
                raise ApiError("UNKNOWN_BARCODE", "El código no existe en el catálogo.", 404, False, "enter_sku")
            if not self.db.record_scan(request.client_event_id, reception_id, request.model_dump()):
                return self.get(reception_id)
            line = next((item for item in reception["lines"] if item["match"]["selected_sku"] == product["sku"]), None)
            if line:
                line["counted_quantity"] += request.quantity
                event_type = "item_scanned"
            else:
                item = next((item for item in reception["unexpected_items"] if item["sku"] == product["sku"]), None)
                if item:
                    item["counted_quantity"] += request.quantity
                else:
                    reception["unexpected_items"].append({"sku": product["sku"], "description": product["name"], "counted_quantity": request.quantity})
                event_type = "unexpected_item_scanned"
            self._recalculate(reception)
            self.db.save_reception(reception)
            self._event(reception_id, event_type, "human", {"client_event_id": request.client_event_id, "sku": product["sku"], "quantity": request.quantity})
            return self.get(reception_id)

    def finalize(self, reception_id: str) -> ReceptionView:
        with self._lock:
            reception = self._load(reception_id)
            if reception["status"] != "receiving":
                self._invalid_transition(reception, "finalize")
            self._recalculate(reception)
            facts = []
            has_discrepancy = bool(reception["unexpected_items"])
            for line in reception["lines"]:
                item = line.get("discrepancy")
                if line["match"]["status"] == "matched" and item and item["type"] != "ok":
                    has_discrepancy = True
                    product = self.db.product(line["match"]["selected_sku"])
                    if item["type"] == "missing":
                        facts.append({
                            "sku": line["match"]["selected_sku"],
                            "description": product["name"] if product else line["source_text"],
                            "expected_quantity": line["expected_quantity"],
                            "counted_quantity": line["counted_quantity"],
                            "missing_quantity": item["missing_quantity"],
                        })
            snapshot = {
                "provider_name": reception["document"].get("provider_name"),
                "remit_number": reception["document"].get("remit_number"),
                "verified_by_human": True,
                "facts": facts,
                "unexpected_items": json.loads(json.dumps(reception["unexpected_items"])),
            }
            reception["status"] = "ready_to_claim" if has_discrepancy else "closed"
            self._recalculate(reception)
            self.db.save_reception(reception, snapshot)
            self._event(reception_id, "reception_finalized", "human", {"has_discrepancy": has_discrepancy})
            if reception["status"] == "closed":
                self._event(reception_id, "reception_closed", "backend", {"conforming": True})
            return self.get(reception_id)

    async def claim(self, reception_id: str) -> ClaimView:
        with self._lock:
            reception = self._load(reception_id)
            if reception["status"] != "ready_to_claim":
                self._invalid_transition(reception, "claim")
            if reception.get("claim") is not None:
                return ClaimView.model_validate(reception["claim"])
            snapshot = self.db.get_snapshot(reception_id)
            if snapshot is None:
                raise ApiError("INVALID_STATE_TRANSITION", "La recepción no tiene snapshot final.", 409, False, "finalize")
            trace_id = _id("trace")
        response: dict[str, Any] | None = None
        for _attempt in range(2):
            candidate = await self.qvac.draft_claim(snapshot, trace_id)
            if self._claim_is_grounded(candidate, snapshot):
                response = candidate
                break
        facts = snapshot["facts"]
        if response is None:
            subject = f"Reclamo de recepción — Remito {snapshot.get('remit_number') or 'sin número'}"
            opening = "Se registraron diferencias en la recepción."
            closing = "Solicitamos revisar el detalle adjunto."
            grounding_status, generated_by = "safe_fallback", "safe_fallback"
        else:
            subject, opening, closing = response["subject"], response["opening"], response["closing"]
            grounding_status, generated_by = "validated", "qvac_local"
        rows = ["| SKU | Descripción | Esperado | Contado | Faltante |", "|---|---|---:|---:|---:|"]
        rows.extend(f"| {f['sku']} | {f['description']} | {f['expected_quantity']} | {f['counted_quantity']} | {f['missing_quantity']} |" for f in facts)
        for item in snapshot.get("unexpected_items", []):
            rows.append(f"| {item['sku']} | {item['description']} (inesperado) | 0 | {item['counted_quantity']} | 0 |")
        claim = {
            "claim_id": _id("claim"), "status": "draft", "subject": subject,
            "body": "\n\n".join([opening, "\n".join(rows), closing]), "facts": facts,
            "grounding_status": grounding_status, "generated_by": generated_by, "trace_id": trace_id,
        }
        with self._lock:
            reception = self._load(reception_id)
            reception["claim"] = claim
            reception["latest_trace_id"] = trace_id
            self.db.save_reception(reception)
            self._event(reception_id, "claim_generated", "qvac" if response else "backend", {"claim_id": claim["claim_id"], "grounding_status": grounding_status})
        return ClaimView.model_validate(claim)

    @staticmethod
    def _claim_is_grounded(candidate: dict[str, Any], snapshot: dict[str, Any]) -> bool:
        required = {"subject", "opening", "closing", "mentioned_skus", "trace_id"}
        if set(candidate) != required or not all(isinstance(candidate.get(key), str) for key in {"subject", "opening", "closing", "trace_id"}):
            return False
        allowed_skus = {fact["sku"] for fact in snapshot.get("facts", [])}
        allowed_skus |= {item["sku"] for item in snapshot.get("unexpected_items", [])}
        if not isinstance(candidate["mentioned_skus"], list) or not set(candidate["mentioned_skus"]).issubset(allowed_skus):
            return False
        text = " ".join([candidate["subject"], candidate["opening"], candidate["closing"]])
        mentioned_sku_tokens = set(re.findall(r"[A-ZÁÉÍÓÚÑ0-9]+(?:-[A-ZÁÉÍÓÚÑ0-9]+){2,}", text.upper()))
        if not mentioned_sku_tokens.issubset(allowed_skus):
            return False
        allowed_numbers = set(re.findall(r"\d+", str(snapshot.get("remit_number") or "")))
        for fact in snapshot.get("facts", []):
            allowed_numbers.update(str(fact[key]) for key in ("expected_quantity", "counted_quantity", "missing_quantity"))
        for item in snapshot.get("unexpected_items", []):
            allowed_numbers.add(str(item["counted_quantity"]))
        return set(re.findall(r"\d+", text)).issubset(allowed_numbers)

    def close(self, reception_id: str) -> ReceptionView:
        with self._lock:
            reception = self._load(reception_id)
            if reception["status"] != "ready_to_claim" or reception.get("claim") is None:
                self._invalid_transition(reception, "close")
            reception["status"] = "closed"
            self._recalculate(reception)
            self.db.save_reception(reception)
            self._event(reception_id, "reception_closed", "human", {"conforming": False})
            return self.get(reception_id)

    def document_path(self, reception_id: str) -> Path:
        reception = self._load(reception_id)
        candidates = list(self.settings.upload_dir.glob(f"{reception_id}.*"))
        if not candidates:
            raise ApiError("RECEPTION_NOT_FOUND", "El documento no existe.", 404, False, "return_home")
        return candidates[0]

    def reset(self) -> None:
        if not self.settings.demo_mode:
            raise ApiError("INVALID_STATE_TRANSITION", "El reset solo está disponible en modo demo.", 404)
        self.db.reset_demo()
        if self.settings.upload_dir.exists():
            for child in self.settings.upload_dir.iterdir():
                if child.is_file() or child.is_symlink():
                    child.unlink()
                elif child.is_dir():
                    shutil.rmtree(child)

    @staticmethod
    def _invalid_transition(reception: dict[str, Any], action: str) -> None:
        raise ApiError(
            "INVALID_STATE_TRANSITION",
            f"No se puede ejecutar {action} desde el estado {reception['status']}.",
            409, False, "refresh", reception.get("latest_trace_id"),
            {"status": reception["status"], "action": action},
        )
