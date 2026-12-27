from __future__ import annotations
import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

from clearcut.config import app_data_dir
from clearcut.rights.sign import public_key_pem, sign

_DB_PATH = app_data_dir() / "rights.sqlite"
_LOCK = threading.Lock()

_SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project TEXT NOT NULL,
    asset TEXT NOT NULL,
    license TEXT,
    license_source TEXT,
    action TEXT,
    payload TEXT,
    signature TEXT,
    public_key TEXT,
    created_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_project ON records(project);
"""


def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(_DB_PATH, timeout=10)
    c.executescript(_SCHEMA)
    return c


def _canonical(project: str, asset: str, license: str, source: str,
               action: str, payload: dict) -> bytes:
    return json.dumps(
        {"project": project, "asset": asset, "license": license,
         "source": source, "action": action, "payload": payload},
        sort_keys=True, separators=(",", ":"),
    ).encode()


def add_record(project: str, asset: str, *, license: str = "",
               license_source: str = "", action: str = "",
               payload: dict | None = None) -> int:
    payload = payload or {}
    body = _canonical(project, asset, license, license_source, action, payload)
    sig = sign(body)
    with _LOCK, _conn() as c:
        cur = c.execute(
            "INSERT INTO records(project,asset,license,license_source,action,"
            "payload,signature,public_key,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (project, asset, license, license_source, action,
             json.dumps(payload), sig.hex(), public_key_pem(),
             datetime.now(timezone.utc).isoformat()),
        )
        return int(cur.lastrowid)


def list_records(project: str) -> list[dict]:
    with _LOCK, _conn() as c:
        rows = c.execute(
            "SELECT id, project, asset, license, license_source, action, "
            "payload, signature, public_key, created_at "
            "FROM records WHERE project=? ORDER BY id",
            (project,),
        ).fetchall()
    cols = ["id", "project", "asset", "license", "license_source", "action",
            "payload", "signature", "public_key", "created_at"]
    return [dict(zip(cols, r, strict=True)) for r in rows]


def export_report(project: str, out_path: str) -> None:
    recs = list_records(project)
    Path(out_path).write_text(
        json.dumps(
            {"project": project, "public_key_pem": public_key_pem(),
             "records": recs},
            indent=2,
        ),
        encoding="utf-8",
    )
