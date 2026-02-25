from __future__ import annotations

from typing import Any, Dict, Type

_REGISTRY: Dict[str, Dict[str, Type[Any]]] = {
    "dataset": {},
    "partitioner": {},
    "model": {},
    "trainer": {},
    "aggregator": {},
    "attack": {},
    "defense": {},
    "metrics": {},
    "logger": {},
}


def _register(category: str, name: str, cls: Type[Any]) -> None:
    _REGISTRY[category][name] = cls


def register_dataset(name: str, cls: Type[Any]) -> None:
    _register("dataset", name, cls)


def register_partitioner(name: str, cls: Type[Any]) -> None:
    _register("partitioner", name, cls)


def register_model(name: str, cls: Type[Any]) -> None:
    _register("model", name, cls)


def register_trainer(name: str, cls: Type[Any]) -> None:
    _register("trainer", name, cls)


def register_aggregator(name: str, cls: Type[Any]) -> None:
    _register("aggregator", name, cls)


def register_attack(name: str, cls: Type[Any]) -> None:
    _register("attack", name, cls)


def register_defense(name: str, cls: Type[Any]) -> None:
    _register("defense", name, cls)


def register_metrics(name: str, cls: Type[Any]) -> None:
    _register("metrics", name, cls)


def register_logger(name: str, cls: Type[Any]) -> None:
    _register("logger", name, cls)


def get_plugin(category: str, name: str) -> Type[Any]:
    items = _REGISTRY.get(category, {})
    if name not in items:
        available = ", ".join(sorted(items.keys()))
        raise ValueError(f"Unknown plugin '{name}' in category '{category}'. Available: [{available}]")
    return items[name]


def list_plugins() -> Dict[str, Dict[str, Type[Any]]]:
    return _REGISTRY
