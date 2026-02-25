from __future__ import annotations

from typing import Any, Dict

from flbench.core.registry import register_attack
from flbench.core.types import ClientUpdate, RoundContext


class SignFlipAttackPlugin:
    name = "sign_flip"
    description = "Sign-flip model poisoning"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = {**self.default_config(), **cfg}

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {"attacker_frac": 0.2, "scale": 1.0}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {
            "fields": [
                {"name": "attacker_frac", "type": "number", "default": 0.2, "min": 0.0, "max": 1.0},
                {"name": "scale", "type": "number", "default": 1.0, "min": 0.0, "max": 10.0},
            ]
        }

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        if cfg.get("scale", 1.0) < 0:
            raise ValueError("attack.sign_flip.scale must be >= 0")

    def apply(self, client_update: ClientUpdate, context: RoundContext) -> ClientUpdate:
        scale = self.cfg["scale"]
        for k in client_update.state_dict:
            client_update.state_dict[k] = -scale * client_update.state_dict[k]
        client_update.metadata["attacked"] = True
        return client_update


register_attack(SignFlipAttackPlugin.name, SignFlipAttackPlugin)
