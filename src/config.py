"""Configuration loading with CLI override support."""
from __future__ import annotations

import argparse
import os
from typing import Any, Dict

import yaml

DEFAULT_CONFIG = os.path.join("config", "default.yaml")


def load_config(path: str | None = None) -> Dict[str, Any]:
    """Load a YAML configuration file.

    Raises FileNotFoundError with an actionable message rather than a bare
    traceback, because the most common failure is running a script from a
    directory other than the repository root.
    """
    path = path or DEFAULT_CONFIG
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Config file not found: {path!r}. Run scripts from the repository "
            f"root, or pass --config /path/to/config.yaml."
        )
    with open(path, "r", encoding="utf-8") as handle:
        cfg = yaml.safe_load(handle)
    if not isinstance(cfg, dict):
        raise ValueError(f"Config file {path!r} did not parse to a mapping.")
    return cfg


def add_common_args(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """Attach the arguments every script in this repository accepts."""
    parser.add_argument("--config", default=DEFAULT_CONFIG, help="path to a YAML config file")
    parser.add_argument("--seed", type=int, default=None, help="override the configured random seed")
    parser.add_argument("--out", default=None, help="override the output directory")
    return parser


def resolve_seed(cfg: Dict[str, Any], cli_seed: int | None) -> int:
    return int(cli_seed if cli_seed is not None else cfg.get("seed", 0))
