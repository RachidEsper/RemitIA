from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any


class Database:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS receptions (
                    id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    finalized_snapshot TEXT
                );
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    reception_id TEXT NOT NULL,
                    type TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    FOREIGN KEY (reception_id) REFERENCES receptions(id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS scans (
                    client_event_id TEXT PRIMARY KEY,
                    reception_id TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    FOREIGN KEY (reception_id) REFERENCES receptions(id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_during_reception INTEGER NOT NULL DEFAULT 0
                );
                """
            )

    def save_reception(self, payload: dict[str, Any], snapshot: dict[str, Any] | None = None) -> None:
        with self._lock, self.connect() as connection:
            connection.execute(
                """INSERT INTO receptions(id, status, created_at, payload, finalized_snapshot)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET status=excluded.status, payload=excluded.payload,
                   finalized_snapshot=COALESCE(excluded.finalized_snapshot, receptions.finalized_snapshot)""",
                (
                    payload["id"],
                    payload["status"],
                    payload["created_at"],
                    json.dumps(payload, ensure_ascii=False),
                    json.dumps(snapshot, ensure_ascii=False) if snapshot is not None else None,
                ),
            )

    def get_reception(self, reception_id: str) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute("SELECT payload FROM receptions WHERE id = ?", (reception_id,)).fetchone()
        return json.loads(row["payload"]) if row else None

    def get_snapshot(self, reception_id: str) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT finalized_snapshot FROM receptions WHERE id = ?", (reception_id,)
            ).fetchone()
        return json.loads(row["finalized_snapshot"]) if row and row["finalized_snapshot"] else None

    def add_event(self, event: dict[str, Any]) -> None:
        with self._lock, self.connect() as connection:
            connection.execute(
                "INSERT INTO events(id, reception_id, type, created_at, actor, payload) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    event["id"], event["reception_id"], event["type"], event["created_at"],
                    event["actor"], json.dumps(event["payload"], ensure_ascii=False),
                ),
            )

    def events(self, reception_id: str) -> list[dict[str, Any]]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM events WHERE reception_id = ? ORDER BY created_at, id", (reception_id,)
            ).fetchall()
        return [
            {
                "id": row["id"], "reception_id": row["reception_id"], "type": row["type"],
                "created_at": row["created_at"], "actor": row["actor"], "payload": json.loads(row["payload"]),
            }
            for row in rows
        ]

    def record_scan(self, event_id: str, reception_id: str, payload: dict[str, Any]) -> bool:
        try:
            with self._lock, self.connect() as connection:
                connection.execute(
                    "INSERT INTO scans(client_event_id, reception_id, payload) VALUES (?, ?, ?)",
                    (event_id, reception_id, json.dumps(payload, ensure_ascii=False)),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def seed_products(self, products: list[dict[str, Any]]) -> None:
        with self._lock, self.connect() as connection:
            for product in products:
                connection.execute(
                    "INSERT OR IGNORE INTO products(sku, payload, created_during_reception) VALUES (?, ?, 0)",
                    (product["sku"], json.dumps(product, ensure_ascii=False)),
                )

    def products(self) -> list[dict[str, Any]]:
        with self.connect() as connection:
            rows = connection.execute("SELECT payload FROM products ORDER BY sku").fetchall()
        return [json.loads(row["payload"]) for row in rows]

    def product(self, value: str) -> dict[str, Any] | None:
        with self.connect() as connection:
            rows = connection.execute("SELECT payload FROM products").fetchall()
        for row in rows:
            product = json.loads(row["payload"])
            if product["sku"] == value or product.get("barcode") == value:
                return product
        return None

    def add_product(self, product: dict[str, Any]) -> bool:
        try:
            with self._lock, self.connect() as connection:
                connection.execute(
                    "INSERT INTO products(sku, payload, created_during_reception) VALUES (?, ?, 1)",
                    (product["sku"], json.dumps(product, ensure_ascii=False)),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def reset_demo(self) -> None:
        with self._lock, self.connect() as connection:
            connection.execute("DELETE FROM events")
            connection.execute("DELETE FROM scans")
            connection.execute("DELETE FROM receptions")
            connection.execute("DELETE FROM products WHERE created_during_reception = 1")

