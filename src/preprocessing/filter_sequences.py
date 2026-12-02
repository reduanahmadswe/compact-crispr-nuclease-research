"""Filter raw family FASTA/TSV pairs and log every exclusion with its reason.

The exclusion log is a deliverable, not a side effect: a benchmark that does
not report what it removed cannot be compared with another benchmark.
"""
from __future__ import annotations

import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
if _ROOT not in _sys.path:
    _sys.path.insert(0, _ROOT)   # allow `python src/<pkg>/<module>.py` from the repo root

import argparse
import os
from typing import Any, Dict, Iterable, List, Tuple

import pandas as pd


def read_fasta(path: str) -> Iterable[Tuple[str, str]]:
    """Yield (accession, sequence) from a UniProt-style FASTA file."""
    acc, chunks = None, []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip()
            if line.startswith(">"):
                if acc is not None:
                    yield acc, "".join(chunks)
                parts = line[1:].split("|")
                acc = parts[1] if len(parts) > 2 else line[1:].split()[0]
                chunks = []
            elif line:
                chunks.append(line)
    if acc is not None:
        yield acc, "".join(chunks)


def filter_family(tsv_path: str, fasta_path: str, family: str,
                  cfg_filter: Dict[str, Any]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Return (kept, excluded) frames for one family.

    `excluded` carries one row per dropped accession with a `reason` column.
    """
    meta = pd.read_csv(tsv_path, sep="\t")
    seqs = dict(read_fasta(fasta_path))
    allowed = set(cfg_filter["allowed_residues"])

    lo = meta["Length"].quantile(cfg_filter["length_percentile_low"] / 100.0)
    hi = meta["Length"].quantile(cfg_filter["length_percentile_high"] / 100.0)
    lo = max(lo, cfg_filter["absolute_min_length"])
    hi = min(hi, cfg_filter["absolute_max_length"])

    kept_rows: List[Dict[str, Any]] = []
    dropped_rows: List[Dict[str, Any]] = []
    for _, row in meta.iterrows():
        acc = row["Entry"]
        seq = seqs.get(acc)
        reason = None
        if seq is None:
            reason = "no_sequence_in_fasta"
        elif cfg_filter["drop_fragments"] and isinstance(row.get("Fragment"), str):
            reason = "fragment"
        elif set(seq) - allowed:
            reason = "non_standard_residue"
        elif not (lo <= len(seq) <= hi):
            reason = f"length_outside_{int(lo)}_{int(hi)}"
        if reason:
            dropped_rows.append({"accession": acc, "family": family, "reason": reason})
        else:
            kept_rows.append({"accession": acc, "family": family, "length": len(seq),
                              "organism": row.get("Organism"),
                              "protein_existence": row.get("Protein existence"),
                              "reviewed": row.get("Reviewed"), "sequence": seq})
    return pd.DataFrame(kept_rows), pd.DataFrame(dropped_rows)


def main() -> None:
    from src.config import add_common_args, load_config
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--raw", default=None, help="directory holding <family>.tsv/.fasta")
    args = parser.parse_args()
    cfg = load_config(args.config)
    raw = args.raw or cfg["paths"]["raw"]
    out = args.out or cfg["paths"]["processed"]
    os.makedirs(out, exist_ok=True)

    kept_all, dropped_all = [], []
    for family in cfg["uniprot"]["families"]:
        tsv, fasta = os.path.join(raw, f"{family}.tsv"), os.path.join(raw, f"{family}.fasta")
        if not (os.path.isfile(tsv) and os.path.isfile(fasta)):
            raise FileNotFoundError(
                f"Missing raw files for {family!r}. Run scripts/download_data.py first."
            )
        kept, dropped = filter_family(tsv, fasta, family, cfg["filtering"])
        print(f"[filter] {family}: kept {len(kept)}, dropped {len(dropped)}", flush=True)
        kept_all.append(kept)
        dropped_all.append(dropped)

    kept_df = pd.concat(kept_all, ignore_index=True)
    dropped_df = pd.concat(dropped_all, ignore_index=True)
    kept_df.to_parquet(os.path.join(out, "sequences_filtered.parquet")) \
        if _parquet_available() else kept_df.to_csv(os.path.join(out, "sequences_filtered.csv"), index=False)
    dropped_df.to_csv(os.path.join(out, "exclusion_log.csv"), index=False)
    with open(os.path.join(out, "sequences_filtered.fasta"), "w", encoding="utf-8") as handle:
        for _, row in kept_df.iterrows():
            handle.write(f">{row.accession}|{row.family}\n{row.sequence}\n")
    print(f"[filter] total kept {len(kept_df)}, total dropped {len(dropped_df)}")


def _parquet_available() -> bool:
    try:
        import pyarrow  # noqa: F401
        return True
    except ImportError:
        return False


if __name__ == "__main__":
    main()
