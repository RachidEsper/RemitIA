from __future__ import annotations

import asyncio
from pathlib import Path

from remitia_api.db import Database
from remitia_api.models import AnswerRequest, AssignRequest, ScanRequest
from remitia_api.qvac import FakeQvacAdapter
from remitia_api.service import ReceptionService, discrepancy
from remitia_api.settings import Settings

PNG = b"\x89PNG\r\n\x1a\n" + b"contract-test"


def make_service(tmp_path: Path) -> ReceptionService:
    repo_root = Path(__file__).resolve().parents[3]
    settings = Settings(
        repo_root=repo_root,
        db_path=tmp_path / "remitia.db",
        upload_dir=tmp_path / "uploads",
        qvac_base_url="http://127.0.0.1:8787",
        qvac_provider="fake",
        demo_mode=True,
        strict_local_ai=False,
        qvac_timeout_seconds=1,
    )
    return ReceptionService(settings, Database(settings.db_path), FakeQvacAdapter())


def reception_in_receiving(service: ReceptionService) -> str:
    reception, path = service.create("remito.png", "image/png", PNG)
    asyncio.run(service.process_document(reception["id"], path, "image/png"))
    view = service.get(reception["id"])
    ambiguous = next(line for line in view.lines if line.match.status == "ambiguous")
    service.answer(
        view.id,
        AnswerRequest(
            question_id=ambiguous.match.question.question_id,
            selected_sku=ambiguous.match.candidates[0].sku,
        ),
    )
    view = service.get(view.id)
    unmatched = next(line for line in view.lines if line.match.status == "unmatched")
    service.assign(view.id, unmatched.line_id, AssignRequest(sku="CAN-LAV-BL"))
    assert service.get(view.id).status == "receiving"
    return view.id


def test_arithmetic_exact_missing_and_over() -> None:
    assert discrepancy(3, 3) == {"type": "ok", "missing_quantity": 0, "over_quantity": 0}
    assert discrepancy(3, 1) == {"type": "missing", "missing_quantity": 2, "over_quantity": 0}
    assert discrepancy(3, 5) == {"type": "over", "missing_quantity": 0, "over_quantity": 2}


def test_scans_are_idempotent_and_unexpected_items_are_separate(tmp_path: Path) -> None:
    service = make_service(tmp_path)
    reception_id = reception_in_receiving(service)
    view = service.get(reception_id)
    direct = next(line for line in view.lines if line.match.selected_sku == "VAL-ESF-012")

    service.scan(reception_id, ScanRequest(client_event_id="scan-1", barcode_or_sku="7790000000016", quantity=2))
    duplicate = service.scan(reception_id, ScanRequest(client_event_id="scan-1", barcode_or_sku="7790000000016", quantity=2))
    assert next(line for line in duplicate.lines if line.line_id == direct.line_id).counted_quantity == 2

    unexpected = service.scan(reception_id, ScanRequest(client_event_id="scan-2", barcode_or_sku="BOM-PRES-100", quantity=1))
    assert unexpected.unexpected_items[0].sku == "BOM-PRES-100"
    assert unexpected.summary.unexpected_units == 1


def test_finalize_freezes_snapshot_and_claim_is_grounded(tmp_path: Path) -> None:
    service = make_service(tmp_path)
    reception_id = reception_in_receiving(service)
    view = service.get(reception_id)
    for line in view.lines:
        quantity = line.expected_quantity
        if line.match.selected_sku != "VAL-ESF-012":
            quantity -= 1
        if quantity:
            service.scan(
                reception_id,
                ScanRequest(client_event_id=f"scan-{line.line_id}", barcode_or_sku=line.match.selected_sku, quantity=quantity),
            )
    finalized = service.finalize(reception_id)
    assert finalized.status == "ready_to_claim"
    frozen = service.db.get_snapshot(reception_id)
    claim = asyncio.run(service.claim(reception_id))
    assert claim.grounding_status == "validated"
    assert service.db.get_snapshot(reception_id) == frozen
    assert service.close(reception_id).status == "closed"


def test_conforming_reception_closes_without_claim(tmp_path: Path) -> None:
    service = make_service(tmp_path)
    reception_id = reception_in_receiving(service)
    for line in service.get(reception_id).lines:
        service.scan(
            reception_id,
            ScanRequest(client_event_id=f"scan-{line.line_id}", barcode_or_sku=line.match.selected_sku, quantity=line.expected_quantity),
        )
    finalized = service.finalize(reception_id)
    assert finalized.status == "closed"
    assert finalized.claim is None
