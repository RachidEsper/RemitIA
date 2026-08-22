from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

ReceptionStatus = Literal[
    "draft",
    "processing_document",
    "needs_document_review",
    "receiving",
    "ready_to_claim",
    "closed",
    "failed",
]
MatchStatus = Literal["matched", "ambiguous", "unmatched", "unresolved"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ModelInfo(StrictModel):
    capability: Literal["ocr", "text"]
    name: str
    loaded: bool


class QvacHealth(StrictModel):
    status: Literal["starting", "ready", "degraded"]
    local: bool = True
    models: list[ModelInfo] = Field(default_factory=list)


class HealthView(StrictModel):
    status: Literal["starting", "ready", "degraded"]
    api: Literal["ready"] = "ready"
    database: Literal["ready"] = "ready"
    qvac: QvacHealth


class Product(StrictModel):
    sku: str = Field(min_length=1)
    barcode: str | None = None
    name: str = Field(min_length=1)
    unit: str = "unidad"
    aliases: list[str] = Field(default_factory=list)
    attributes: dict[str, str] = Field(default_factory=dict)
    created_during_reception: bool = False


class CatalogView(StrictModel):
    catalog_id: str
    products: list[Product]


class Candidate(StrictModel):
    sku: str
    name: str


class Question(StrictModel):
    question_id: str
    text: str
    answer_mode: Literal["choice"] = "choice"


class Evidence(StrictModel):
    block_ids: list[str] = Field(default_factory=list)
    confidence: float | None = Field(default=None, ge=0, le=1)


class MatchView(StrictModel):
    status: MatchStatus
    selected_sku: str | None = None
    score: float | None = Field(default=None, ge=0, le=1)
    candidates: list[Candidate] = Field(default_factory=list)
    question: Question | None = None
    reason: str | None = None


class Discrepancy(StrictModel):
    type: Literal["ok", "missing", "over"]
    missing_quantity: int = Field(default=0, ge=0)
    over_quantity: int = Field(default=0, ge=0)


class ReceptionLine(StrictModel):
    line_id: str
    source_text: str
    normalized_description: str | None = None
    evidence: Evidence
    expected_quantity: int | None = Field(default=None, ge=1)
    unit: str = "unidad"
    match: MatchView
    counted_quantity: int = Field(default=0, ge=0)
    discrepancy: Discrepancy | None = None


class UnexpectedItem(StrictModel):
    sku: str
    description: str
    counted_quantity: int = Field(ge=1)


class DocumentView(StrictModel):
    filename: str
    preview_url: str
    provider_name: str | None = None
    remit_number: str | None = None
    ocr_quality: float | None = Field(default=None, ge=0, le=1)
    warnings: list[str] = Field(default_factory=list)


class Summary(StrictModel):
    expected_lines: int = Field(ge=0)
    resolved_lines: int = Field(ge=0)
    units_expected: int = Field(ge=0)
    units_counted: int = Field(ge=0)
    missing_units: int = Field(ge=0)
    unexpected_units: int = Field(ge=0)


class ClaimFact(StrictModel):
    sku: str
    description: str
    expected_quantity: int = Field(ge=0)
    counted_quantity: int = Field(ge=0)
    missing_quantity: int = Field(ge=0)


class ClaimView(StrictModel):
    claim_id: str
    status: Literal["draft"] = "draft"
    subject: str
    body: str
    facts: list[ClaimFact]
    grounding_status: Literal["validated", "safe_fallback"]
    generated_by: Literal["qvac_local", "safe_fallback"]
    trace_id: str


class ReceptionView(StrictModel):
    id: str
    status: ReceptionStatus
    created_at: datetime
    document: DocumentView
    lines: list[ReceptionLine] = Field(default_factory=list)
    unexpected_items: list[UnexpectedItem] = Field(default_factory=list)
    summary: Summary
    claim: ClaimView | None = None
    latest_trace_id: str


class ReceptionCreated(StrictModel):
    reception_id: str
    status: Literal["processing_document"]
    poll_url: str


class AnswerRequest(StrictModel):
    question_id: str
    selected_sku: str


class NewProduct(StrictModel):
    sku: str = Field(min_length=1)
    name: str = Field(min_length=1)


class AssignRequest(StrictModel):
    sku: str | None = None
    new_product: NewProduct | None = None
    mark_unresolved: bool | None = None

    @model_validator(mode="after")
    def exactly_one_action(self) -> "AssignRequest":
        actions = [self.sku is not None, self.new_product is not None, self.mark_unresolved is True]
        if sum(actions) != 1:
            raise ValueError("exactly one assignment action is required")
        return self


class ScanRequest(StrictModel):
    client_event_id: str = Field(min_length=1)
    barcode_or_sku: str = Field(min_length=1)
    quantity: int = Field(ge=1)


class EmptyBody(StrictModel):
    pass


class EventView(StrictModel):
    id: str
    reception_id: str
    type: str
    created_at: datetime
    actor: Literal["human", "backend", "qvac"]
    payload: dict[str, Any]

