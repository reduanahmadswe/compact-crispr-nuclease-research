"""BLASTp top-hit and de-novo profile-HMM baselines.

Why the HMMs are rebuilt here instead of downloaded: the class labels in this
study come from InterPro/Pfam signatures, which *are* profile HMMs. Scoring
test sequences with the Pfam HMMs would evaluate a model against labels it
produced, so the comparison would be circular. Building a fresh HMM from the
training fold only removes that circularity.

Both functions shell out to external binaries (BLAST+, HMMER). They verify the
binary exists first and raise an actionable EnvironmentError otherwise.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from typing import Dict, Iterable, List, Sequence, Tuple

import pandas as pd


def _require(binary: str) -> str:
    found = shutil.which(binary)
    if found is None:
        raise EnvironmentError(
            f"{binary!r} not found on PATH. Install BLAST+ / HMMER "
            f"(conda install -c bioconda blast hmmer) or run this step on Colab."
        )
    return found


def write_fasta(records: Iterable[Tuple[str, str]], path: str) -> str:
    with open(path, "w", encoding="utf-8") as handle:
        for name, seq in records:
            handle.write(f">{name}\n{seq}\n")
    return path


def blast_top_hit(train: Sequence[Tuple[str, str]], test: Sequence[Tuple[str, str]],
                  train_labels: Dict[str, str], evalue: float = 10.0,
                  threads: int = 4) -> pd.DataFrame:
    """Label each test sequence by the label of its best BLASTp hit in train.

    Returns one row per test sequence with the predicted label, the hit
    accession, the percent identity and the bitscore. Sequences with no hit get
    a null prediction rather than being dropped, so recall is not inflated.
    """
    makedb, blastp = _require("makeblastdb"), _require("blastp")
    with tempfile.TemporaryDirectory() as tmp:
        db = write_fasta(train, os.path.join(tmp, "train.fasta"))
        query = write_fasta(test, os.path.join(tmp, "test.fasta"))
        subprocess.run([makedb, "-in", db, "-dbtype", "prot"], check=True,
                       capture_output=True, text=True)
        out = os.path.join(tmp, "hits.tsv")
        proc = subprocess.run(
            [blastp, "-query", query, "-db", db, "-outfmt", "6 qseqid sseqid pident bitscore",
             "-max_target_seqs", "5", "-evalue", str(evalue), "-num_threads", str(threads),
             "-out", out], capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"blastp failed:\n{proc.stderr[-2000:]}")
        cols = ["query", "subject", "pident", "bitscore"]
        hits = pd.read_csv(out, sep="\t", names=cols) if os.path.getsize(out) else pd.DataFrame(columns=cols)

    best = (hits.sort_values("bitscore", ascending=False)
                .drop_duplicates("query").set_index("query")) if len(hits) else pd.DataFrame()
    rows = []
    for name, _ in test:
        if name in best.index:
            hit = best.loc[name]
            rows.append({"accession": name, "predicted": train_labels.get(hit.subject),
                         "hit": hit.subject, "pident": float(hit.pident),
                         "bitscore": float(hit.bitscore)})
        else:
            rows.append({"accession": name, "predicted": None, "hit": None,
                         "pident": None, "bitscore": None})
    return pd.DataFrame(rows)


def hmm_profiles_from_training(train_by_label: Dict[str, List[Tuple[str, str]]],
                               work_dir: str, aligner: str = "mafft") -> Dict[str, str]:
    """Build one profile HMM per label from training sequences only.

    Requires an aligner (MAFFT by default) plus hmmbuild. Returns label -> .hmm path.
    """
    align_exe, hmmbuild = _require(aligner), _require("hmmbuild")
    os.makedirs(work_dir, exist_ok=True)
    profiles: Dict[str, str] = {}
    for label, records in train_by_label.items():
        if len(records) < 2:
            print(f"[hmm] skipping {label!r}: needs >=2 training sequences, has {len(records)}")
            continue
        safe = "".join(c if c.isalnum() else "_" for c in label)
        fasta = write_fasta(records, os.path.join(work_dir, f"{safe}.fasta"))
        msa = os.path.join(work_dir, f"{safe}.afa")
        with open(msa, "w", encoding="utf-8") as handle:
            proc = subprocess.run([align_exe, "--auto", fasta], stdout=handle,
                                  stderr=subprocess.PIPE, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"{aligner} failed for {label!r}:\n{proc.stderr[-1000:]}")
        hmm = os.path.join(work_dir, f"{safe}.hmm")
        proc = subprocess.run([hmmbuild, hmm, msa], capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"hmmbuild failed for {label!r}:\n{proc.stderr[-1000:]}")
        profiles[label] = hmm
    return profiles


def hmm_classify(profiles: Dict[str, str], test: Sequence[Tuple[str, str]],
                 work_dir: str) -> pd.DataFrame:
    """Score test sequences against every de-novo profile; predict the best score."""
    hmmsearch = _require("hmmsearch")
    os.makedirs(work_dir, exist_ok=True)
    query = write_fasta(test, os.path.join(work_dir, "test.fasta"))
    scores: Dict[str, Dict[str, float]] = {name: {} for name, _ in test}
    for label, hmm in profiles.items():
        out = os.path.join(work_dir, "hits.tbl")
        proc = subprocess.run([hmmsearch, "--tblout", out, "-E", "10", hmm, query],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"hmmsearch failed for {label!r}:\n{proc.stderr[-1000:]}")
        with open(out, "r", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("#"):
                    continue
                parts = line.split()
                if len(parts) > 5 and parts[0] in scores:
                    scores[parts[0]][label] = max(scores[parts[0]].get(label, -1e9), float(parts[5]))
    rows = []
    for name, _ in test:
        per_label = scores[name]
        best = max(per_label, key=per_label.get) if per_label else None
        rows.append({"accession": name, "predicted": best,
                     "score": per_label.get(best) if best else None})
    return pd.DataFrame(rows)
