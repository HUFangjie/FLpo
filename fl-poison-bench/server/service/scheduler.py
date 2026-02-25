from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
from typing import Dict

from server.service.runner import run_one_experiment


class Scheduler:
    """MVP scheduler with extensible executor abstraction (future Celery/K8s)."""

    def __init__(self) -> None:
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.futures: Dict[int, Future] = {}

    def submit(self, exp_id: int, config: dict) -> None:
        self.futures[exp_id] = self.executor.submit(run_one_experiment, exp_id, config)

    def cancel(self, exp_id: int) -> bool:
        fut = self.futures.get(exp_id)
        if not fut:
            return False
        return fut.cancel()


scheduler = Scheduler()
