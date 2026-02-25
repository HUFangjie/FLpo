from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from flbench.core.config import resolve_runtime_config
from server.service.scheduler import scheduler
from server.storage.models import create_experiment, get_experiment, list_experiments, update_experiment

router = APIRouter(prefix="/api/experiments", tags=["experiments"])


@router.post("")
def create_experiment_api(payload: Dict[str, Any]):
    cfg = resolve_runtime_config(payload)
    eid = create_experiment(cfg["experiment"]["name"], cfg)
    return {"id": eid}


@router.post("/{eid}/run")
def run_experiment_api(eid: int):
    exp = get_experiment(eid)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    scheduler.submit(eid, exp["config"])
    return {"status": "submitted"}


@router.post("/{eid}/cancel")
def cancel_experiment_api(eid: int):
    ok = scheduler.cancel(eid)
    if ok:
        update_experiment(eid, status="CANCELLED")
    return {"cancelled": ok}


@router.get("")
def list_experiments_api():
    return list_experiments()


@router.get("/{eid}")
def get_experiment_api(eid: int):
    exp = get_experiment(eid)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return exp


@router.get("/{eid}/artifacts")
def get_artifacts(eid: int):
    exp = get_experiment(eid)
    if not exp or not exp.get("run_dir"):
        raise HTTPException(status_code=404, detail="No artifacts")
    run = Path(exp["run_dir"])
    files = ["config_resolved.yaml", "metrics.csv", "metrics.json", "model_final.pt", "stdout.log"]
    out = []
    for f in files:
        p = run / f
        if p.exists():
            out.append({"name": f, "url": f"/api/experiments/{eid}/artifacts/{f}"})
    return out


@router.get("/{eid}/artifacts/{fname}")
def download_artifact(eid: int, fname: str):
    from fastapi.responses import FileResponse

    exp = get_experiment(eid)
    if not exp or not exp.get("run_dir"):
        raise HTTPException(status_code=404, detail="No run dir")
    path = Path(exp["run_dir"]) / fname
    if not path.exists():
        raise HTTPException(status_code=404, detail="Artifact not found")
    return FileResponse(path)
