from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
from torch.utils.data import Dataset

from flbench.core.registry import register_partitioner


class IIDPartitionerPlugin:
    name = "iid"
    description = "Uniform IID partition"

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

    def partition(self, train_dataset: Dataset, num_clients: int, seed: int) -> Dict[int, List[int]]:
        rs = np.random.RandomState(seed)
        idx = np.arange(len(train_dataset))
        rs.shuffle(idx)
        chunks = np.array_split(idx, num_clients)
        return {i: c.tolist() for i, c in enumerate(chunks)}


register_partitioner(IIDPartitionerPlugin.name, IIDPartitionerPlugin)
