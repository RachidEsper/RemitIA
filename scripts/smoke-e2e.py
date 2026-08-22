#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
import uuid

BASE_URL = "http://127.0.0.1:8000"


def request(method: str, path: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    with urllib.request.urlopen(urllib.request.Request(BASE_URL + path, data=data, headers=headers, method=method), timeout=65) as response:
        body = response.read()
    return json.loads(body) if body else {}


def upload() -> dict:
    boundary = "----remitia-smoke"
    png = b"\x89PNG\r\n\x1a\n" + b"smoke"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"smoke.png\"\r\nContent-Type: image/png\r\n\r\n").encode() + png + f"\r\n--{boundary}--\r\n".encode()
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    with urllib.request.urlopen(urllib.request.Request(BASE_URL + "/api/v1/receptions", data=body, headers=headers, method="POST"), timeout=65) as response:
        return json.loads(response.read())


def main() -> int:
    health = request("GET", "/api/v1/health")
    if health["status"] != "ready":
        raise RuntimeError(f"API is not ready: {health}")
    created = upload()
    reception_id = created["reception_id"]
    for _ in range(80):
        view = request("GET", created["poll_url"])
        if view["status"] != "processing_document":
            break
        time.sleep(0.75)
    if view["status"] != "needs_document_review":
        raise RuntimeError(f"unexpected state after extraction: {view['status']}")
    ambiguous = next(line for line in view["lines"] if line["match"]["status"] == "ambiguous")
    view = request("POST", f"/api/v1/receptions/{reception_id}/answers", {"question_id": ambiguous["match"]["question"]["question_id"], "selected_sku": ambiguous["match"]["candidates"][0]["sku"]})
    unmatched = next(line for line in view["lines"] if line["match"]["status"] == "unmatched")
    view = request("POST", f"/api/v1/receptions/{reception_id}/lines/{unmatched['line_id']}/assign", {"sku": "CAN-LAV-BL"})
    if view["status"] != "receiving":
        raise RuntimeError("reception did not advance to receiving")
    for line in view["lines"]:
        quantity = line["expected_quantity"]
        if line["match"]["selected_sku"] == ambiguous["match"]["candidates"][0]["sku"]:
            quantity -= 1
        request("POST", f"/api/v1/receptions/{reception_id}/scans", {"client_event_id": f"scan_{uuid.uuid4().hex}", "barcode_or_sku": line["match"]["selected_sku"], "quantity": quantity})
    view = request("POST", f"/api/v1/receptions/{reception_id}/finalize", {})
    if view["status"] != "ready_to_claim":
        raise RuntimeError("missing item did not produce ready_to_claim")
    claim = request("POST", f"/api/v1/receptions/{reception_id}/claim", {})
    if claim["grounding_status"] not in {"validated", "safe_fallback"}:
        raise RuntimeError("claim was not grounded")
    view = request("POST", f"/api/v1/receptions/{reception_id}/close", {})
    if view["status"] != "closed":
        raise RuntimeError("reception did not close")
    request("POST", "/api/v1/demo/reset")
    request("POST", "/api/v1/demo/reset")
    print(json.dumps({"status": "ok", "reception_id": reception_id, "claim_id": claim["claim_id"]}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, urllib.error.URLError) as error:
        print(f"smoke failed: {error}", file=sys.stderr)
        raise SystemExit(1)

