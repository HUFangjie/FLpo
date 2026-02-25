from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import torch


@dataclass
class RoundContext:
    round_id: int
    seed: int
    device: str
    num_clients: int
    frac_participate: float
    attacker_frac: float
    attacker_ids: List[int] = field(default_factory=list)
    selected_client_ids: List[int] = field(default_factory=list)
    notes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ClientUpdate:
    client_id: int
    num_samples: int
    state_dict: Dict[str, torch.Tensor]
    update_norm: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DefenseResult:
    kept_ids: List[int]
    removed_ids: List[int]
    weights: Optional[Dict[int, float]] = None
    scores: Optional[Dict[int, float]] = None
    notes: Optional[Dict[str, Any]] = None
