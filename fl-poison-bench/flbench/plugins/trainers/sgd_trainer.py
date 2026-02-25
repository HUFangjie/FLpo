from __future__ import annotations

from typing import Any, Dict, Tuple

import torch
import torch.nn.functional as F

from flbench.core.registry import register_trainer


class SGDTrainerPlugin:
    name = "sgd_trainer"
    description = "SGD local trainer"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = cfg

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {"momentum": 0.0}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {"fields": [{"name": "momentum", "type": "number", "default": 0.0, "min": 0.0, "max": 0.99}]}

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        m = cfg.get("momentum", 0.0)
        if m < 0 or m >= 1:
            raise ValueError("trainer.sgd_trainer.momentum must in [0,1)")

    def local_train(self, model, dataloader, epochs: int, lr: float, device: str) -> Tuple[Dict[str, torch.Tensor], Dict[str, float]]:
        model.train()
        optim = torch.optim.SGD(model.parameters(), lr=lr, momentum=self.cfg.get("momentum", 0.0))
        losses = []
        for _ in range(epochs):
            for x, y in dataloader:
                x, y = x.to(device), y.to(device)
                optim.zero_grad()
                logits = model(x)
                loss = F.cross_entropy(logits, y)
                loss.backward()
                optim.step()
                losses.append(float(loss.item()))
        return {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}, {"train_loss": sum(losses) / max(1, len(losses))}


register_trainer(SGDTrainerPlugin.name, SGDTrainerPlugin)
