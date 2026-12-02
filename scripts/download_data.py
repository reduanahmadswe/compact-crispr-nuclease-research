"""Download the UniProtKB family sets described in config/default.yaml.

Sequence data is NOT redistributed in this repository. UniProtKB is available
under CC BY 4.0, but re-hosting tens of thousands of sequences would bloat the
repository and freeze a release that should be re-fetched and re-dated. This
script reproduces the dataset and writes a provenance manifest.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import add_common_args, load_config          # noqa: E402
from src.data_collection.fetch_uniprot import download_families  # noqa: E402


def main() -> int:
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    args = parser.parse_args()
    cfg = load_config(args.config)
    out_dir = args.out or cfg["paths"]["raw"]
    os.makedirs(out_dir, exist_ok=True)
    try:
        manifest = download_families(cfg, out_dir)
    except RuntimeError as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1
    path = os.path.join(cfg["paths"]["metadata"], "download_manifest.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=1)
    print(f"[done] raw data in {out_dir}, manifest at {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
