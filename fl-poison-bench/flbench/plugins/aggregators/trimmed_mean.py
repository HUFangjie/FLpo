from __future__ import annotations

from typing import Any, Dict, List, Optional

import torch

from flbench.core.registry import register_aggregator
from flbench.core.types import ClientUpdate


class TrimmedMeanAggregatorPlugin:
    name = "trimmed_mean"
    description = "Coordinate-wise trimmed mean"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = {**self.default_config(), **cfg}

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {"trim_ratio": 0.1}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {"fields": [{"name": "trim_ratio", "type": "number", "default": 0.1, "min": 0.0, "max": 0.4}]}

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        t = cfg.get("trim_ratio", 0.1)
        if t < 0 or t >= 0.5:
            raise ValueError("aggregator.trimmed_mean.trim_ratio must in [0,0.5)")

    def aggregate(self, updates: List[ClientUpdate], weights: Optional[Dict[int, float]] = None) -> Dict[str, torch.Tensor]:
        if not updates:
            raise ValueError("No updates")
        ratio = self.cfg["trim_ratio"]
        out = {}
        for k in updates[0].state_dict.keys():
            stacked = torch.stack([u.state_dict[k].float() for u in updates], dim=0)
            n = stacked.shape[0]
            trim = int(n * ratio)
            vals, _ = torch.sort(stacked, dim=0)
            if trim > 0:
                vals = vals[trim:-trim]
            out[k] = vals.mean(dim=0)
        return out


register_aggregator(TrimmedMeanAggregatorPlugin.name, TrimmedMeanAggregatorPlugin)
