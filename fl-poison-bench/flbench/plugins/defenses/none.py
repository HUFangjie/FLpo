from __future__ import annotations

from typing import Any, Dict, List, Tuple

from flbench.core.registry import register_defense
from flbench.core.types import ClientUpdate, DefenseResult, RoundContext


class NoDefensePlugin:
    name = "none"
    description = "No defense"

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

    def defend(self, updates: List[ClientUpdate], context: RoundContext) -> Tuple[List[ClientUpdate], DefenseResult]:
        ids = [u.client_id for u in updates]
        return updates, DefenseResult(kept_ids=ids, removed_ids=[])


register_defense(NoDefensePlugin.name, NoDefensePlugin)
