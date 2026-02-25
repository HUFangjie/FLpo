from __future__ import annotations

from typing import Any, Dict, Tuple

from torch.utils.data import Dataset
from torchvision import datasets, transforms

from flbench.core.registry import register_dataset


class MNISTDatasetPlugin:
    name = "mnist"
    description = "MNIST dataset with normalization"

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self.cfg = {**self.default_config(), **cfg}

    @staticmethod
    def default_config() -> Dict[str, Any]:
        return {"root": "./data", "download": True}

    @staticmethod
    def schema() -> Dict[str, Any]:
        return {
            "fields": [
                {"name": "root", "type": "string", "default": "./data", "description": "Dataset root path"},
                {"name": "download", "type": "boolean", "default": True, "description": "Download if missing"},
            ]
        }

    @staticmethod
    def validate_config(cfg: Dict[str, Any]) -> None:
        if "root" in cfg and not isinstance(cfg["root"], str):
            raise ValueError("dataset.mnist.root must be a string")

    def load(self) -> Tuple[Dataset, Dataset, Dict[str, Any]]:
        tfm = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.1307,), (0.3081,))])
        train = datasets.MNIST(self.cfg["root"], train=True, download=self.cfg["download"], transform=tfm)
        test = datasets.MNIST(self.cfg["root"], train=False, download=self.cfg["download"], transform=tfm)
        return train, test, {"num_classes": 10, "input_shape": [1, 28, 28]}


register_dataset(MNISTDatasetPlugin.name, MNISTDatasetPlugin)
