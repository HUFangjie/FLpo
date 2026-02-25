from __future__ import annotations

from fastapi import APIRouter, WebSocket

from server.service.stream import hub

router = APIRouter(tags=["ws"])


@router.websocket("/ws/experiments/{eid}/logs")
async def ws_logs(websocket: WebSocket, eid: int):
    await websocket.accept()
    q = hub.subscribe(eid, "logs")
    while True:
        msg = await q.get()
        await websocket.send_json(msg)


@router.websocket("/ws/experiments/{eid}/metrics")
async def ws_metrics(websocket: WebSocket, eid: int):
    await websocket.accept()
    q = hub.subscribe(eid, "metrics")
    while True:
        msg = await q.get()
        await websocket.send_json(msg)
