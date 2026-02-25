from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Dict

import yaml

from flbench.core.registry import get_plugin
from flbench.plugins import ensure_plugins_loaded


def _merge_defaults(cfg: Dict[str, Any]) -> Dict[str, Any]:
    cfg = deepcopy(cfg)
    cfg.setdefault("experiment", {})
    cfg.setdefault("federated", {})
    cfg["experiment"].setdefault("name", "fl_experiment")
    cfg["experiment"].setdefault("seed", 42)
    cfg["experiment"].setdefault("rounds", 10)
    cfg["experiment"].setdefault("device", "auto")
    cfg["federated"].setdefault("num_clients", 20)
    cfg["federated"].setdefault("frac_participate", 0.2)
    cfg["federated"].setdefault("local_epochs", 1)
    cfg["federated"].setdefault("batch_size", 64)
    cfg["federated"].setdefault("lr", 0.01)
    cfg.setdefault("metrics", [{"name": "basic", "config": {}}])
    return cfg


def validate_plugins(cfg: Dict[str, Any]) -> None:
    ensure_plugins_loaded()
    sections = ["dataset", "partitioner", "model", "trainer", "aggregator", "attack", "defense"]
    for sec in sections:
        item = cfg.get(sec, {})
        name = item.get("name")
        if not name:
            raise ValueError(f"Config missing '{sec}.name'")
        cls = get_plugin(sec, name)
        cls.validate_config(item.get("config", {}))

    for m in cfg.get("metrics", []):
        cls = get_plugin("metrics", m["name"])
        cls.validate_config(m.get("config", {}))


def load_and_resolve_config(path: Path) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    cfg = _merge_defaults(cfg)
    validate_plugins(cfg)
    return cfg


def resolve_runtime_config(cfg: Dict[str, Any]) -> Dict[str, Any]:
    cfg = _merge_defaults(cfg)
    validate_plugins(cfg)
    return cfg
