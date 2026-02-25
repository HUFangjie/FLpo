from __future__ import annotations

from typing import Any, Dict, List, Tuple

import torch

from flbench.core.registry import register_defense
from flbench.core.types import ClientUpdate, DefenseResult, RoundContext


class NormClippingDefensePlugin:
    name = "norm_clipping"
    description = "Clip client model norm to max_norm"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = {**self.default_config(), **cfg}

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {"max_norm": 50.0}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {"fields": [{"name": "max_norm", "type": "number", "default": 50.0, "min": 0.1}]}

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        if cfg.get("max_norm", 50.0) <= 0:
            raise ValueError("defense.norm_clipping.max_norm must > 0")

    def defend(self, updates: List[ClientUpdate], context: RoundContext) -> Tuple[List[ClientUpdate], DefenseResult]:
        max_norm = self.cfg["max_norm"]
        scores = {}
        for upd in updates:
            norm = 0.0
            for p in upd.state_dict.values():
                norm += torch.norm(p.float()).item()
            scores[upd.client_id] = norm
            if norm > max_norm:
                scale = max_norm / (norm + 1e-12)
                for k in upd.state_dict:
                    upd.state_dict[k] = upd.state_dict[k] * scale
        return updates, DefenseResult(kept_ids=[u.client_id for u in updates], removed_ids=[], scores=scores)


register_defense(NormClippingDefensePlugin.name, NormClippingDefensePlugin)
