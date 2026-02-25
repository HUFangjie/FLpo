from __future__ import annotations

_loaded = False


def ensure_plugins_loaded() -> None:
    global _loaded
    if _loaded:
        return
    from flbench.plugins.datasets import mnist  # noqa: F401
    from flbench.plugins.partitioners import dirichlet, iid  # noqa: F401
    from flbench.plugins.models import cnn_mnist  # noqa: F401
    from flbench.plugins.trainers import sgd_trainer  # noqa: F401
    from flbench.plugins.aggregators import fedavg, trimmed_mean  # noqa: F401
    from flbench.plugins.attacks import none, sign_flip  # noqa: F401
    from flbench.plugins.defenses import none as dnone, norm_clipping  # noqa: F401
    from flbench.plugins.metrics import basic  # noqa: F401

    _loaded = True
