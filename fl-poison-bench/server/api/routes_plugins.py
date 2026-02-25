from __future__ import annotations

from fastapi import APIRouter, HTTPException

from flbench.core.registry import get_plugin, list_plugins
from flbench.plugins import ensure_plugins_loaded

router = APIRouter(prefix="/api/plugins", tags=["plugins"])


@router.get("")
def get_all_plugins():
    ensure_plugins_loaded()
    out = {}
    for cat, items in list_plugins().items():
        out[cat] = [
            {
                "name": cls.name,
                "description": cls.description,
                "version": "0.1.0",
            }
            for cls in items.values()
        ]
    return out


@router.get("/{category}/{name}")
def get_plugin_schema(category: str, name: str):
    ensure_plugins_loaded()
    try:
        cls = get_plugin(category, name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    return {
        "name": cls.name,
        "description": cls.description,
        "default_config": cls.default_config(),
        "schema": cls.schema(),
    }
