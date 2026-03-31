import json, uuid
from pathlib import Path
from datetime import datetime

DB_PATH = Path("receipts_db.json")

def _load() -> dict:
    if not DB_PATH.exists():
        return {}
    return json.loads(DB_PATH.read_text())

def _save(db: dict):
    DB_PATH.write_text(json.dumps(db, indent=2))

def save_receipt(data: dict) -> str:
    db  = _load()
    rid = str(uuid.uuid4())[:8]
    db[rid] = {"id": rid, "timestamp": datetime.now().isoformat(), **data}
    _save(db)
    return rid

def get_all() -> list:
    return list(_load().values())

def get_by_id(rid: str) -> dict | None:
    return _load().get(rid)