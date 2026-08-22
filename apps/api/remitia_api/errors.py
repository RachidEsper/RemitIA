from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ApiError(Exception):
    code: str
    message: str
    status_code: int = 400
    retryable: bool = False
    user_action: str | None = None
    trace_id: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def envelope(self) -> dict[str, Any]:
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "retryable": self.retryable,
                "user_action": self.user_action,
                "trace_id": self.trace_id,
                "details": self.details,
            }
        }

