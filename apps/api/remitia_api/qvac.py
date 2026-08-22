from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

import httpx

from .errors import ApiError

EXTRACTION_TIMEOUT_SECONDS = 60.0
TEXT_TIMEOUT_SECONDS = 20.0


class QvacAdapter(Protocol):
    is_fake: bool

    async def health(self) -> dict[str, Any]: ...
    async def extract(self, document_path: Path, mime_type: str, trace_id: str) -> dict[str, Any]: ...
    async def match(self, lines: list[dict[str, Any]], trace_id: str) -> dict[str, Any]: ...
    async def draft_claim(self, snapshot: dict[str, Any], trace_id: str) -> dict[str, Any]: ...


class HttpQvacAdapter:
    is_fake = False

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url

    async def _request(
        self,
        method: str,
        path: str,
        trace_id: str,
        timeout_seconds: float,
        **kwargs: Any,
    ) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(base_url=self.base_url, timeout=timeout_seconds) as client:
                response = await client.request(method, path, headers={"X-Trace-Id": trace_id}, **kwargs)
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException as exc:
            raise ApiError(
                "QVAC_TIMEOUT", "El procesamiento local excedió el tiempo disponible.", 504,
                retryable=True, user_action="retry", trace_id=trace_id,
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise ApiError(
                "QVAC_NOT_READY", "El servicio QVAC local no está listo.", 503,
                retryable=True, user_action="wait_and_retry", trace_id=trace_id,
            ) from exc

    async def health(self) -> dict[str, Any]:
        return await self._request(
            "GET", "/internal/v1/health", "health", timeout_seconds=TEXT_TIMEOUT_SECONDS,
        )

    async def extract(self, document_path: Path, mime_type: str, trace_id: str) -> dict[str, Any]:
        with document_path.open("rb") as document:
            return await self._request(
                "POST", "/internal/v1/remits/extract", trace_id,
                timeout_seconds=EXTRACTION_TIMEOUT_SECONDS,
                files={"document": (document_path.name, document, mime_type)},
            )

    async def match(self, lines: list[dict[str, Any]], trace_id: str) -> dict[str, Any]:
        return await self._request(
            "POST", "/internal/v1/catalog/match", trace_id,
            timeout_seconds=TEXT_TIMEOUT_SECONDS, json={"lines": lines},
        )

    async def draft_claim(self, snapshot: dict[str, Any], trace_id: str) -> dict[str, Any]:
        return await self._request(
            "POST", "/internal/v1/claims/draft", trace_id,
            timeout_seconds=TEXT_TIMEOUT_SECONDS, json=snapshot,
        )


class FakeQvacAdapter:
    """Contract adapter for development only. Strict mode rejects it at startup."""

    is_fake = True

    async def health(self) -> dict[str, Any]:
        return {
            "status": "ready",
            "local": True,
            "models": [
                {"capability": "ocr", "configured_name": "contract-fake-ocr", "loaded": True},
                {"capability": "text", "configured_name": "contract-fake-text", "loaded": True},
            ],
        }

    async def extract(self, document_path: Path, mime_type: str, trace_id: str) -> dict[str, Any]:
        return {
            "document": {
                "provider_name": {"value": "Distribuidora Demo", "confidence": 0.94, "evidence_block_ids": ["ocr_1"]},
                "remit_number": {"value": "R-1842", "confidence": 0.92, "evidence_block_ids": ["ocr_2"]},
                "date": {"value": "2026-08-22", "confidence": 0.9, "evidence_block_ids": ["ocr_3"]},
            },
            "ocr": {"quality": 0.82, "blocks": []},
            "lines": [
                {"source_line_id": "source_1", "raw_text": "Valv esf 1/2 x 2", "normalized_description": "Válvula esférica media pulgada", "expected_quantity": 2, "unit": "unidad", "confidence": 0.92, "evidence_block_ids": ["ocr_4"], "warnings": []},
                {"source_line_id": "source_2", "raw_text": "Monoc. mesada Bilbao C? x 3", "normalized_description": "Monocomando mesada Bilbao terminación incierta", "expected_quantity": 3, "unit": "unidad", "confidence": 0.74, "evidence_block_ids": ["ocr_5"], "warnings": ["finish_unclear"]},
                {"source_line_id": "source_3", "raw_text": "Kit proveedor especial x 1", "normalized_description": "Kit proveedor especial", "expected_quantity": 1, "unit": "unidad", "confidence": 0.86, "evidence_block_ids": ["ocr_6"], "warnings": []},
            ],
            "needs_retake": False,
            "uncertainty_reasons": [],
            "model_trace": {"trace_id": trace_id, "ocr_ms": 5, "generation_ms": 5, "validation_attempts": 1},
        }

    async def match(self, lines: list[dict[str, Any]], trace_id: str) -> dict[str, Any]:
        matches: list[dict[str, Any]] = []
        for line in lines:
            candidates = line.get("candidates", [])
            text = line["normalized_description"].lower()
            if "válvula" in text and candidates:
                matches.append({"source_line_id": line["source_line_id"], "status": "matched", "selected_sku": candidates[0]["sku"], "reason": "La descripción identifica producto y medida.", "question": None})
            elif "bilbao" in text and len(candidates) >= 2:
                matches.append({"source_line_id": line["source_line_id"], "status": "ambiguous", "selected_sku": None, "reason": "La terminación no es legible.", "question": {"text": "¿Dice cromado o negro?", "expected_attributes": ["finish"]}})
            else:
                matches.append({"source_line_id": line["source_line_id"], "status": "unmatched", "selected_sku": None, "reason": "No hay un candidato suficientemente cercano.", "question": None})
        return {"matches": matches, "model_trace": {"trace_id": trace_id, "generation_ms": 5, "validation_attempts": 1}}

    async def draft_claim(self, snapshot: dict[str, Any], trace_id: str) -> dict[str, Any]:
        skus = [fact["sku"] for fact in snapshot.get("facts", [])]
        remit = snapshot.get("remit_number") or "sin número"
        return {
            "subject": f"Reclamo por faltante — Remito {remit}",
            "opening": f"Solicitamos revisar la entrega correspondiente al remito {remit}.",
            "closing": "Agradecemos confirmar la reposición o emitir la nota correspondiente.",
            "mentioned_skus": skus,
            "trace_id": trace_id,
        }


def build_qvac_adapter(provider: str, base_url: str) -> QvacAdapter:
    if provider == "fake":
        return FakeQvacAdapter()
    if provider == "http":
        return HttpQvacAdapter(base_url)
    raise RuntimeError(f"Unsupported REMITIA_QVAC_PROVIDER: {provider}")
