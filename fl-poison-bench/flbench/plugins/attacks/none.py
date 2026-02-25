from __future__ import annotations

from typing import Any, Dict

from flbench.core.registry import register_attack
from flbench.core.types import ClientUpdate, RoundContext


class NoAttackPlugin:
    name = "none"
    description = "No attack"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = cfg

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {"attacker_frac": 0.0}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {"fields": [{"name": "attacker_frac", "type": "number", "default": 0.0, "min": 0.0, "max": 1.0}]}

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        af = cfg.get("attacker_frac", 0.0)
        if af < 0 or af > 1:
            raise ValueError("attack.none.attacker_frac must in [0,1]")

    def apply(self, client_update: ClientUpdate, context: RoundContext) -> ClientUpdate:
        return client_update


register_attack(NoAttackPlugin.name, NoAttackPlugin)
