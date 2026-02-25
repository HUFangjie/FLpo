from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any, Dict

from flbench.core.experiment import run_experiment
from flbench.core.utils import build_run_dir
from server.service.stream import hub
from server.storage.models import update_experiment


def run_one_experiment(exp_id: int, config: Dict[str, Any]) -> None:
    run_dir = build_run_dir(config["experiment"]["name"])
    update_experiment(exp_id, status="RUNNING", run_dir=str(run_dir))

    def callback(channel: str, payload: Dict[str, Any]) -> None:
        asyncio.run(hub.publish(exp_id, channel, payload))

    try:
        res = run_experiment(config, run_dir=Path(run_dir), stream_cb=callback)
        update_experiment(exp_id, status="FINISHED", summary_json=res["summary"], run_dir=res["run_dir"])
    except Exception as e:  # noqa: BLE001
        update_experiment(exp_id, status="FAILED", summary_json={"error": str(e)})
        asyncio.run(hub.publish(exp_id, "logs", {"message": f"FAILED: {e}"}))
