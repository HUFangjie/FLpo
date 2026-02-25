from __future__ import annotations

from typing import Any, Dict, List

import torch.nn as nn

from flbench.core.registry import register_model


class SmallCNN(nn.Module):
    def __init__(self, num_classes: int) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Flatten(),
            nn.Linear(32 * 7 * 7, 128),
            nn.ReLU(),
            nn.Linear(128, num_classes),
        )

    def forward(self, x):
        return self.net(x)


class CNNMnistPlugin:
    name = "cnn_mnist"
    description = "Small CNN for MNIST"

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

    def build_model(self, num_classes: int, input_shape: List[int], seed: int):
        return SmallCNN(num_classes)


register_model(CNNMnistPlugin.name, CNNMnistPlugin)
