from __future__ import annotations

import logging
import random
from datetime import datetime
from pathlib import Path

import numpy as np
import torch


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def resolve_device(device: str) -> str:
    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        return "cpu"
    return device


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def build_run_dir(exp_name: str, base_dir: str = "runs") -> Path:
    run_dir = Path(base_dir) / f"{exp_name}_{timestamp()}"
    run_dir.mkdir(parents=True, exist_ok=False)
    return run_dir


def setup_logger(log_path: Path) -> logging.Logger:
    logger = logging.getLogger(f"flbench_{log_path.stem}")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    fh = logging.FileHandler(log_path)
    fh.setFormatter(fmt)

    logger.addHandler(sh)
    logger.addHandler(fh)
    return logger
