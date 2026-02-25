from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
from torch.utils.data import Dataset

from flbench.core.registry import register_partitioner


class DirichletPartitionerPlugin:
    name = "dirichlet"
    description = "Dirichlet non-IID partition by class"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = {**self.default_config(), **cfg}

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {"alpha": 0.5}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {"fields": [{"name": "alpha", "type": "number", "default": 0.5, "min": 0.01, "description": "Dirichlet alpha"}]}

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        alpha = cfg.get("alpha", 0.5)
        if alpha <= 0:
            raise ValueError("partitioner.dirichlet.alpha must be > 0")

    def partition(self, train_dataset: Dataset, num_clients: int, seed: int) -> Dict[int, List[int]]:
        rs = np.random.RandomState(seed)
        labels = np.array(train_dataset.targets)
        n_classes = int(labels.max() + 1)
        client_indices = {i: [] for i in range(num_clients)}
        for c in range(n_classes):
            c_idx = np.where(labels == c)[0]
            rs.shuffle(c_idx)
            props = rs.dirichlet([self.cfg["alpha"]] * num_clients)
            cuts = (np.cumsum(props) * len(c_idx)).astype(int)[:-1]
            splits = np.split(c_idx, cuts)
            for i, sp in enumerate(splits):
                client_indices[i].extend(sp.tolist())
        return client_indices


register_partitioner(DirichletPartitionerPlugin.name, DirichletPartitionerPlugin)
