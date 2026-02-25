from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from server.storage.db import get_conn


def create_experiment(name: str, config: Dict[str, Any]) -> int:
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO experiments(name, status, config_json) VALUES(?, ?, ?)",
        (name, "CREATED", json.dumps(config)),
    )
    conn.commit()
    eid = cur.lastrowid
    conn.close()
    return int(eid)


def update_experiment(eid: int, **kwargs: Any) -> None:
    conn = get_conn()
    sets, vals = [], []
    for k, v in kwargs.items():
        if k.endswith("_json") and isinstance(v, (dict, list)):
            v = json.dumps(v)
        sets.append(f"{k} = ?")
        vals.append(v)
    vals.append(eid)
    conn.execute(f"UPDATE experiments SET {', '.join(sets)}, updated_at=CURRENT_TIMESTAMP WHERE id = ?", vals)
    conn.commit()
    conn.close()


def get_experiment(eid: int) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM experiments WHERE id = ?", (eid,)).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["config"] = json.loads(d.pop("config_json"))
    if d.get("summary_json"):
        d["summary"] = json.loads(d["summary_json"])
    else:
        d["summary"] = None
    return d


def list_experiments() -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM experiments ORDER BY id DESC").fetchall()
    conn.close()
    out = []
    for row in rows:
        d = dict(row)
        d["config"] = json.loads(d.pop("config_json"))
        d["summary"] = json.loads(d["summary_json"]) if d.get("summary_json") else None
        out.append(d)
    return out
