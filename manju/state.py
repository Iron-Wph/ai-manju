from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class StateStore:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                fingerprint TEXT PRIMARY KEY,
                kind TEXT NOT NULL,
                status TEXT NOT NULL,
                external_id TEXT,
                payload_json TEXT NOT NULL,
                result_json TEXT,
                error TEXT,
                updated_at TEXT NOT NULL
            )
            """
        )
        self.connection.commit()

    def get(self, fingerprint: str) -> dict | None:
        row = self.connection.execute(
            "SELECT * FROM tasks WHERE fingerprint = ?", (fingerprint,)
        ).fetchone()
        if not row:
            return None
        result = dict(row)
        for field in ("payload_json", "result_json"):
            if result.get(field):
                result[field.removesuffix("_json")] = json.loads(result[field])
        return result

    def upsert(
        self,
        fingerprint: str,
        kind: str,
        status: str,
        payload: dict,
        external_id: str | None = None,
        result: dict | None = None,
        error: str | None = None,
    ) -> None:
        self.connection.execute(
            """
            INSERT INTO tasks (
                fingerprint, kind, status, external_id, payload_json,
                result_json, error, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(fingerprint) DO UPDATE SET
                status=excluded.status,
                external_id=excluded.external_id,
                result_json=excluded.result_json,
                error=excluded.error,
                updated_at=excluded.updated_at
            """,
            (
                fingerprint,
                kind,
                status,
                external_id,
                json.dumps(payload, ensure_ascii=False),
                json.dumps(result, ensure_ascii=False) if result else None,
                error,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

