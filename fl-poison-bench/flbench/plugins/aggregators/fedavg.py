from __future__ import annotations

from typing import Any, Dict, List, Optional

import torch

from flbench.core.registry import register_aggregator
from flbench.core.types import ClientUpdate


class FedAvgAggregatorPlugin:
    name = "fedavg"
    description = "FedAvg weighted aggregation"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = cfg

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {"fields": []}

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        return

    def aggregate(self, updates: List[ClientUpdate], weights: Optional[Dict[int, float]] = None) -> Dict[str, torch.Tensor]:
        if not updates:
            raise ValueError("No client updates to aggregate")
        total = 0.0
        agg = {k: torch.zeros_like(v) for k, v in updates[0].state_dict.items()}
        for upd in updates:
            w = weights.get(upd.client_id, upd.num_samples) if weights else upd.num_samples
            total += w
            for k, v in upd.state_dict.items():
                agg[k] += v * float(w)
        for k in agg:
            agg[k] /= max(total, 1e-12)
        return agg


register_aggregator(FedAvgAggregatorPlugin.name, FedAvgAggregatorPlugin)
