from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import pandas as pd
import torch
import yaml
from torch.utils.data import DataLoader, Subset

from flbench.core.config import resolve_runtime_config
from flbench.core.registry import get_plugin
from flbench.core.types import ClientUpdate, RoundContext
from flbench.core.utils import build_run_dir, resolve_device, set_seed, setup_logger
from flbench.plugins import ensure_plugins_loaded

StreamCb = Optional[Callable[[str, Dict[str, Any]], None]]


def _state_norm(state: Dict[str, torch.Tensor]) -> float:
    total = 0.0
    for v in state.values():
        total += torch.norm(v.float()).item()
    return float(total)


def run_experiment(cfg: Dict[str, Any], run_dir: Path | None = None, stream_cb: StreamCb = None) -> Dict[str, Any]:
    ensure_plugins_loaded()
    cfg = resolve_runtime_config(cfg)
    exp = cfg["experiment"]
    fed = cfg["federated"]

    run_dir = run_dir or build_run_dir(exp["name"])
    logger = setup_logger(run_dir / "stdout.log")
    with open(run_dir / "config_resolved.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, sort_keys=False, allow_unicode=True)

    set_seed(exp["seed"])
    device = resolve_device(exp["device"])
    logger.info("Starting experiment on device=%s", device)

    dataset = get_plugin("dataset", cfg["dataset"]["name"])(cfg["dataset"].get("config", {}))
    train_set, test_set, meta = dataset.load()

    partitioner = get_plugin("partitioner", cfg["partitioner"]["name"])(cfg["partitioner"].get("config", {}))
    client_indices = partitioner.partition(train_set, fed["num_clients"], exp["seed"])

    model_plug = get_plugin("model", cfg["model"]["name"])(cfg["model"].get("config", {}))
    global_model = model_plug.build_model(meta["num_classes"], meta["input_shape"], exp["seed"]).to(device)

    trainer = get_plugin("trainer", cfg["trainer"]["name"])(cfg["trainer"].get("config", {}))
    aggregator = get_plugin("aggregator", cfg["aggregator"]["name"])(cfg["aggregator"].get("config", {}))
    attack = get_plugin("attack", cfg["attack"]["name"])(cfg["attack"].get("config", {}))
    defense = get_plugin("defense", cfg["defense"]["name"])(cfg["defense"].get("config", {}))
    metric_plugins = [get_plugin("metrics", m["name"])(m.get("config", {})) for m in cfg.get("metrics", [])]

    attacker_frac = cfg.get("attack", {}).get("config", {}).get("attacker_frac", 0.0)
    attacker_count = int(fed["num_clients"] * attacker_frac)
    attacker_ids = list(range(attacker_count))

    test_loader = DataLoader(test_set, batch_size=256, shuffle=False)
    rows: List[Dict[str, Any]] = []

    for rnd in range(1, exp["rounds"] + 1):
        round_seed = exp["seed"] + rnd
        set_seed(round_seed)

        choose = max(1, int(fed["num_clients"] * fed["frac_participate"]))
        selected = sorted(torch.randperm(fed["num_clients"]).tolist()[:choose])
        ctx = RoundContext(
            round_id=rnd,
            seed=round_seed,
            device=device,
            num_clients=fed["num_clients"],
            frac_participate=fed["frac_participate"],
            attacker_frac=attacker_frac,
            attacker_ids=attacker_ids,
            selected_client_ids=selected,
        )
        updates: List[ClientUpdate] = []

        for cid in selected:
            subset = Subset(train_set, client_indices[cid])
            loader = DataLoader(subset, batch_size=fed["batch_size"], shuffle=True)
            local_model = deepcopy(global_model).to(device)
            state, stats = trainer.local_train(
                local_model,
                loader,
                epochs=fed["local_epochs"],
                lr=fed["lr"],
                device=device,
            )
            upd = ClientUpdate(cid, len(subset), state, _state_norm(state), metadata=stats)
            if cid in attacker_ids:
                upd = attack.apply(upd, ctx)
            updates.append(upd)

        defended_updates, defense_result = defense.defend(updates, ctx)
        new_state = aggregator.aggregate(defended_updates, defense_result.weights if defense_result else None)
        global_model.load_state_dict(new_state)

        round_metrics: Dict[str, Any] = {"round": rnd}
        for mp in metric_plugins:
            round_metrics.update(mp.compute(global_model, test_loader, ctx, device))
        rows.append(round_metrics)
        logger.info("Round %s metrics: %s", rnd, round_metrics)
        if stream_cb:
            stream_cb("logs", {"round": rnd, "message": f"Round {rnd}: {round_metrics}"})
            stream_cb("metrics", round_metrics)

    df = pd.DataFrame(rows)
    df.to_csv(run_dir / "metrics.csv", index=False)
    summary = {
        "final": rows[-1] if rows else {},
        "best_test_acc": float(df["test_acc"].max()) if "test_acc" in df.columns else None,
        "run_dir": str(run_dir),
    }
    with open(run_dir / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    torch.save(global_model.state_dict(), run_dir / "model_final.pt")

    if stream_cb:
        stream_cb("logs", {"message": "Experiment finished"})
    return {"summary": summary, "run_dir": str(run_dir)}
