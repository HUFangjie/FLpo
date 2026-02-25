from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Any, DefaultDict, Dict, List


class StreamHub:
    def __init__(self) -> None:
        self.log_queues: DefaultDict[int, List[asyncio.Queue]] = defaultdict(list)
        self.metric_queues: DefaultDict[int, List[asyncio.Queue]] = defaultdict(list)

    def subscribe(self, exp_id: int, channel: str) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        if channel == "logs":
            self.log_queues[exp_id].append(q)
        else:
            self.metric_queues[exp_id].append(q)
        return q

    async def publish(self, exp_id: int, channel: str, payload: Dict[str, Any]) -> None:
        queues = self.log_queues[exp_id] if channel == "logs" else self.metric_queues[exp_id]
        for q in queues:
            await q.put(payload)


hub = StreamHub()
