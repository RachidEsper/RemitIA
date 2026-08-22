from __future__ import annotations

from pathlib import Path
from typing import Annotated

from fastapi import BackgroundTasks, Body, FastAPI, File, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from .db import Database
from .errors import ApiError
from .models import (
    AnswerRequest,
    AssignRequest,
    CatalogView,
    ClaimView,
    EventView,
    HealthView,
    QvacHealth,
    ReceptionCreated,
    ReceptionView,
    ScanRequest,
)
from .qvac import build_qvac_adapter
from .service import ReceptionService
from .settings import Settings

MAX_DOCUMENT_BYTES = 12 * 1024 * 1024


def _mime_from_content(content: bytes) -> str | None:
    if content.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    return None


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    qvac = build_qvac_adapter(settings.qvac_provider, settings.qvac_base_url, settings.qvac_timeout_seconds)
    if settings.strict_local_ai and qvac.is_fake:
        raise RuntimeError("REMITIA_STRICT_LOCAL_AI=true rejects REMITIA_QVAC_PROVIDER=fake")
    db = Database(settings.db_path)
    service = ReceptionService(settings, db, qvac)
    app = FastAPI(title="RemitIA API", version="1.4", docs_url="/api/docs", openapi_url="/api/openapi.json")
    app.state.settings = settings
    app.state.service = service

    @app.exception_handler(ApiError)
    async def api_error_handler(_request: Request, error: ApiError) -> JSONResponse:
        return JSONResponse(status_code=error.status_code, content=error.envelope())

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_request: Request, error: RequestValidationError) -> JSONResponse:
        api_error = ApiError(
            "INVALID_MODEL_OUTPUT", "La solicitud no cumple el contrato.", 422, False,
            "check_input", details={"errors": jsonable_encoder(error.errors())},
        )
        return JSONResponse(status_code=422, content=api_error.envelope())

    @app.get("/api/v1/health", response_model=HealthView)
    async def health() -> HealthView:
        try:
            raw = await qvac.health()
            models = [
                {
                    "capability": model["capability"],
                    "name": model.get("name") or model.get("configured_name") or "unknown",
                    "loaded": bool(model.get("loaded")),
                }
                for model in raw.get("models", [])
                if model.get("capability") in {"ocr", "text"}
            ]
            qvac_status = "ready" if raw.get("status") == "ready" and all(m["loaded"] for m in models) else "degraded"
        except ApiError:
            qvac_status, models = "degraded", []
        return HealthView(status=qvac_status, qvac=QvacHealth(status=qvac_status, models=models))

    @app.get("/api/v1/catalog", response_model=CatalogView)
    def catalog() -> CatalogView:
        return service.catalog()

    @app.post("/api/v1/receptions", response_model=ReceptionCreated, status_code=202)
    async def create_reception(background_tasks: BackgroundTasks, document: Annotated[UploadFile, File(...)]) -> ReceptionCreated:
        content = await document.read(MAX_DOCUMENT_BYTES + 1)
        if len(content) > MAX_DOCUMENT_BYTES:
            raise ApiError("INVALID_FILE", "La imagen supera el máximo de 12 MB.", 413, False, "choose_smaller_file")
        mime_type = _mime_from_content(content)
        if mime_type is None:
            raise ApiError("INVALID_FILE", "Solo se aceptan imágenes JPG o PNG válidas.", 415, False, "choose_jpg_or_png")
        payload, path = service.create(document.filename or "remito", mime_type, content)
        background_tasks.add_task(service.process_document, payload["id"], path, mime_type)
        return ReceptionCreated(
            reception_id=payload["id"], status="processing_document",
            poll_url=f"/api/v1/receptions/{payload['id']}",
        )

    @app.get("/api/v1/receptions/{reception_id}", response_model=ReceptionView)
    def get_reception(reception_id: str) -> ReceptionView:
        return service.get(reception_id)

    @app.get("/api/v1/receptions/{reception_id}/events", response_model=list[EventView])
    def get_events(reception_id: str) -> list[EventView]:
        return [EventView.model_validate(event) for event in service.events(reception_id)]

    @app.get("/api/v1/receptions/{reception_id}/document")
    def get_document(reception_id: str) -> FileResponse:
        path = service.document_path(reception_id)
        media_type = "image/jpeg" if path.suffix == ".jpg" else "image/png"
        return FileResponse(path, media_type=media_type, filename=path.name)

    @app.post("/api/v1/receptions/{reception_id}/answers", response_model=ReceptionView)
    def answer(reception_id: str, body: AnswerRequest) -> ReceptionView:
        return service.answer(reception_id, body)

    @app.post("/api/v1/receptions/{reception_id}/lines/{line_id}/assign", response_model=ReceptionView)
    def assign(reception_id: str, line_id: str, body: AssignRequest) -> ReceptionView:
        return service.assign(reception_id, line_id, body)

    @app.post("/api/v1/receptions/{reception_id}/scans", response_model=ReceptionView)
    def scan(reception_id: str, body: ScanRequest) -> ReceptionView:
        return service.scan(reception_id, body)

    @app.post("/api/v1/receptions/{reception_id}/finalize", response_model=ReceptionView)
    def finalize(reception_id: str, _body: Annotated[dict, Body()] = {}) -> ReceptionView:
        if _body:
            raise ApiError("INVALID_MODEL_OUTPUT", "Finalize requiere un body vacío.", 422, False, "remove_body_fields")
        return service.finalize(reception_id)

    @app.post("/api/v1/receptions/{reception_id}/claim", response_model=ClaimView)
    async def claim(reception_id: str, _body: Annotated[dict, Body()] = {}) -> ClaimView:
        if _body:
            raise ApiError("INVALID_MODEL_OUTPUT", "Claim requiere un body vacío.", 422, False, "remove_body_fields")
        return await service.claim(reception_id)

    @app.post("/api/v1/receptions/{reception_id}/close", response_model=ReceptionView)
    def close(reception_id: str, _body: Annotated[dict, Body()] = {}) -> ReceptionView:
        if _body:
            raise ApiError("INVALID_MODEL_OUTPUT", "Close requiere un body vacío.", 422, False, "remove_body_fields")
        return service.close(reception_id)

    @app.post("/api/v1/demo/reset", status_code=204)
    def reset() -> Response:
        service.reset()
        return Response(status_code=204)

    web_build = settings.repo_root / "apps/web/build"
    if web_build.is_dir():
        app.mount("/", StaticFiles(directory=web_build, html=True), name="web")
    return app


app = create_app()
