from __future__ import annotations

from typing import Any, Dict

import torch
import torch.nn.functional as F

from flbench.core.registry import register_metrics


class BasicMetricsPlugin:
    name = "basic"
    description = "test_loss and test_acc"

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

    def compute(self, global_model, test_loader, context, device: str) -> Dict[str, float]:
        global_model.eval()
        total_loss = 0.0
        total = 0
        correct = 0
        with torch.no_grad():
            for x, y in test_loader:
                x, y = x.to(device), y.to(device)
                logits = global_model(x)
                loss = F.cross_entropy(logits, y)
                total_loss += float(loss.item()) * y.shape[0]
                pred = logits.argmax(dim=1)
                correct += int((pred == y).sum().item())
                total += y.shape[0]
        return {
            "train_loss": 0.0,
            "test_loss": total_loss / max(total, 1),
            "test_acc": correct / max(total, 1),
        }


register_metrics(BasicMetricsPlugin.name, BasicMetricsPlugin)
