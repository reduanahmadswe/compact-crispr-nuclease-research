"""Thin wrapper around `mmseqs easy-cluster` for homology-aware clustering.

MMseqs2 is an external binary. There is no win-64 conda build, so on Windows
run this under WSL2 or on Colab. The wrapper checks for the binary first and
fails with that instruction rather than a confusing subprocess error.
"""
from __future__ import annotations

import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
if _ROOT not in _sys.path:
    _sys.path.insert(0, _ROOT)   # allow `python src/<pkg>/<module>.py` from the repo root

import argparse
import os
import shutil
import subprocess
import tempfile
from typing import Dict

import pandas as pd


def check_binary(binary: str = "mmseqs") -> str:
    found = shutil.which(binary)
    if found is None:
        raise EnvironmentError(
            f"{binary!r} not found on PATH. MMseqs2 has no native Windows build; "
            f"install it under WSL2 (`conda install -c bioconda mmseqs2`) or run "
            f"this step on Colab. See docs/computational_architecture.md."
        )
    return found


def easy_cluster(fasta: str, out_prefix: str, min_seq_id: float = 0.30,
                 coverage: float = 0.80, cov_mode: int = 0,
                 threads: int | None = None, binary: str = "mmseqs") -> str:
    """Run mmseqs easy-cluster and return the path of the cluster TSV."""
    exe = check_binary(binary)
    os.makedirs(os.path.dirname(out_prefix) or ".", exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [exe, "easy-cluster", fasta, out_prefix, tmp,
               "--min-seq-id", str(min_seq_id),
               "-c", str(coverage),
               "--cov-mode", str(cov_mode)]
        if threads:
            cmd += ["--threads", str(threads)]
        print("[mmseqs]", " ".join(cmd), flush=True)
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"mmseqs failed (exit {proc.returncode}):\n{proc.stderr[-2000:]}")
    tsv = f"{out_prefix}_cluster.tsv"
    if not os.path.isfile(tsv):
        raise RuntimeError(f"mmseqs reported success but {tsv!r} is missing.")
    return tsv


def load_clusters(tsv: str) -> Dict[str, str]:
    """Map member accession -> cluster representative accession."""
    frame = pd.read_csv(tsv, sep="\t", header=None, names=["representative", "member"])
    strip = lambda s: str(s).split("|")[0]
    return {strip(m): strip(r) for r, m in zip(frame.representative, frame.member)}


def main() -> None:
    from src.config import add_common_args, load_config
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--fasta", required=True)
    args = parser.parse_args()
    cfg = load_config(args.config)
    cl = cfg["clustering"]
    out = args.out or os.path.join(cfg["paths"]["processed"], "clusters")
    tsv = easy_cluster(args.fasta, out, cl["min_seq_id"], cl["coverage"],
                       cl["cov_mode"], binary=cl["mmseqs_binary"])
    mapping = load_clusters(tsv)
    print(f"[mmseqs] {len(mapping)} sequences in {len(set(mapping.values()))} clusters -> {tsv}")


if __name__ == "__main__":
    main()
