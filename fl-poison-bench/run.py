import argparse
from pathlib import Path

from flbench.core.config import load_and_resolve_config
from flbench.core.experiment import run_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="FL Poison Bench CLI")
    parser.add_argument("--config", type=str, required=True, help="Path to YAML config")
    args = parser.parse_args()

    cfg = load_and_resolve_config(Path(args.config))
    run_experiment(cfg)


if __name__ == "__main__":
    main()
