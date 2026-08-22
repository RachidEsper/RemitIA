from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import pytest

from remitia_api.db import Database
from remitia_api.errors import ApiError
from remitia_api.models import AssignRequest
from remitia_api.qvac import FakeQvacAdapter
from remitia_api.service import ReceptionService
from remitia_api.settings import Settings

PNG = b"\x89PNG\r\n\x1a\n" + b"whitelist-test"


def settings(tmp_path: Path) -> Settings:
    return Settings(
        repo_root=Path(__file__).resolve().parents[3],
        db_path=tmp_path / "remitia.db",
        upload_dir=tmp_path / "uploads",
        qvac_base_url="http://127.0.0.1:8787",
        qvac_provider="fake",
        demo_mode=True,
        strict_local_ai=False,
        qvac_timeout_seconds=1,
    )


class HallucinatingAdapter(FakeQvacAdapter):
    async def match(self, lines: list[dict[str, Any]], trace_id: str) -> dict[str, Any]:
        return {
            "matches": [
                {"source_line_id": line["source_line_id"], "status": "matched", "selected_sku": "SKU-INVENTADO", "reason": "invalid", "question": None}
                for line in lines
            ]
        }


def test_model_sku_outside_shortlist_fails_closed(tmp_path: Path) -> None:
    config = settings(tmp_path)
    service = ReceptionService(config, Database(config.db_path), HallucinatingAdapter())
    reception, path = service.create("remito.png", "image/png", PNG)
    asyncio.run(service.process_document(reception["id"], path, "image/png"))

    view = service.get(reception["id"])
    assert view.status == "failed"
    assert "INVALID_MODEL_OUTPUT" in view.document.warnings
    assert all(product.sku != "SKU-INVENTADO" for product in service.catalog().products)


def test_human_product_creation_is_unique(tmp_path: Path) -> None:
    config = settings(tmp_path)
    service = ReceptionService(config, Database(config.db_path), FakeQvacAdapter())
    reception, path = service.create("remito.png", "image/png", PNG)
    asyncio.run(service.process_document(reception["id"], path, "image/png"))
    view = service.get(reception["id"])
    unmatched = next(line for line in view.lines if line.match.status == "unmatched")
    service.assign(view.id, unmatched.line_id, AssignRequest(new_product={"sku": "KIT-NUEVO", "name": "Kit nuevo"}))

    second, second_path = service.create("otro.png", "image/png", PNG)
    asyncio.run(service.process_document(second["id"], second_path, "image/png"))
    second_view = service.get(second["id"])
    second_unmatched = next(line for line in second_view.lines if line.match.status == "unmatched")
    with pytest.raises(ApiError) as error:
        service.assign(second_view.id, second_unmatched.line_id, AssignRequest(new_product={"sku": "KIT-NUEVO", "name": "Duplicado"}))
    assert error.value.code == "SKU_ALREADY_EXISTS"

