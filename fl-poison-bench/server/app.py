from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from server.api.routes_experiments import router as exp_router
from server.api.routes_plugins import router as plugin_router
from server.api.ws import router as ws_router
from server.storage.db import init_db

app = FastAPI(title="FL Poison Bench")

init_db()
app.include_router(plugin_router)
app.include_router(exp_router)
app.include_router(ws_router)

static_dir = Path("server/static")
if static_dir.exists():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
