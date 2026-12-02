"""Run the benchmark pipeline stage by stage.

Stages: download -> filter -> cluster -> split -> embed -> baselines -> probe -> evaluate.
Each stage writes its outputs to disk and is skipped if those outputs already
exist, so an interrupted Colab session resumes instead of restarting.

Stages that need an external binary (cluster, baselines) or a GPU (embed) will
stop with an actionable message if their dependency is absent.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import add_common_args, load_config  # noqa: E402

STAGES = ["download", "filter", "cluster", "split", "embed", "baselines", "probe", "evaluate"]


def main() -> int:
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--stages", default="all",
                        help=f"comma-separated subset of {','.join(STAGES)} (default: all)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the plan and the state of each stage, run nothing")
    args = parser.parse_args()
    cfg = load_config(args.config)
    wanted = STAGES if args.stages == "all" else [s.strip() for s in args.stages.split(",")]
    unknown = [s for s in wanted if s not in STAGES]
    if unknown:
        print(f"[error] unknown stage(s): {unknown}; choose from {STAGES}", file=sys.stderr)
        return 2

    raw, processed = cfg["paths"]["raw"], cfg["paths"]["processed"]
    seqs_csv = os.path.join(processed, "sequences_filtered.csv")
    outputs = {
        "download": os.path.join(raw, next(iter(cfg["uniprot"]["families"])) + ".fasta"),
        "filter": seqs_csv,
        "cluster": os.path.join(processed, "clusters_cluster.tsv"),
        "split": os.path.join(processed, "splits.csv"),
        "embed": os.path.join(processed, "embeddings"),
        "baselines": os.path.join(cfg["paths"]["results"], "tables", "baseline_predictions.csv"),
        "probe": os.path.join(cfg["paths"]["results"], "tables", "probe_predictions.csv"),
        "evaluate": os.path.join(cfg["paths"]["results"], "tables", "stratified_results.csv"),
    }
    for stage in wanted:
        done = os.path.exists(outputs[stage])
        print(f"[{stage:9s}] expected output: {outputs[stage]}  "
              f"({'present - would skip' if done else 'absent - would run'})")
    if args.dry_run:
        print("\n[dry-run] nothing executed.")
        return 0
    print("\n[run_pipeline] Stage execution beyond --dry-run is not implemented yet; "
          "see PROJECT_STATUS.md. Run the stage modules directly, e.g.:\n"
          "  python src/data_collection/fetch_uniprot.py\n"
          "  python src/preprocessing/filter_sequences.py\n"
          "  python src/clustering/run_mmseqs.py --fasta data/processed/sequences_filtered.fasta\n"
          "  python src/clustering/make_splits.py --sequences ... --clusters ...")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
