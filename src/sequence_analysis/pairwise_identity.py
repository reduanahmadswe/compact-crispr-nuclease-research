"""Pairwise local-alignment percent identity for a sampled set of
compact RNA-guided nuclease sequences (UniProt / InterPro families).

Writes data/identity_matrix.npy  (float32, n x n, percent identity
normalised by the shorter sequence) and data/sample_seqs.csv.
"""
import os
import time
import numpy as np
import pandas as pd
from multiprocessing import Pool

MAT = "data/identity_matrix.npy"
SAMP = "data/sample_seqs.csv"
_seqs = None


def _init(seqs):
    global _seqs
    _seqs = seqs


def _row(i):
    from Bio.Align import PairwiseAligner
    aln = PairwiseAligner(scoring="blastp")
    aln.mode = "local"
    si = _seqs[i]
    n = len(_seqs)
    out = np.zeros(n, dtype=np.float32)
    for j in range(i + 1, n):
        sj = _seqs[j]
        try:
            a = aln.align(si, sj)[0]
            ai, aj = a[0], a[1]
            m = sum(1 for x, y in zip(ai, aj) if x == y and x != "-")
            out[j] = 100.0 * m / min(len(si), len(sj))
        except Exception:
            out[j] = np.nan
    return i, out


def build_sample():
    from Bio import SeqIO
    plan = {"Cas12f1like_IPR010095": 400, "TnpBlike_IPR053522": 300,
            "IscBlike_IPR047693": 300, "Cas9_IPR028629": 120,
            "Cas12a_IPR027620": 66, "Cas12b_IPR053603": 21,
            "Cas12k_IPR049868": 101}
    rows = []
    for fam, n in plan.items():
        meta = pd.read_csv(f"data/{fam}.tsv", sep="\t")
        ok = set(meta[(meta["Fragment"].isna())
                      & (meta["Length"].between(150, 1800))]["Entry"])
        recs = [(r.id.split("|")[1], str(r.seq))
                for r in SeqIO.parse(f"data/{fam}.fasta", "fasta")
                if r.id.split("|")[1] in ok]
        idx = np.random.default_rng(0).permutation(len(recs))[:n]
        for i in idx:
            rows.append((fam, recs[i][0], recs[i][1]))
    samp = pd.DataFrame(rows, columns=["family", "acc", "seq"])
    samp = samp[~samp.seq.str.contains("X|B|Z|J|U|O")].reset_index(drop=True)
    samp.to_csv(SAMP, index=False)
    return samp


if __name__ == "__main__":
    samp = build_sample()
    seqs = samp.seq.tolist()
    n = len(seqs)
    print("sequences:", n, flush=True)
    ident = np.zeros((n, n), dtype=np.float32)
    np.fill_diagonal(ident, 100.0)
    t0 = time.time()
    with Pool(processes=18, initializer=_init, initargs=(seqs,)) as pool:
        for k, (i, row) in enumerate(pool.imap_unordered(_row, range(n), chunksize=4)):
            ident[i, i + 1:] = row[i + 1:]
            ident[i + 1:, i] = row[i + 1:]
            if k % 100 == 0:
                print(f"{k}/{n} rows  {time.time()-t0:.0f}s", flush=True)
    np.save(MAT, ident)
    print("saved", ident.shape, f"{time.time()-t0:.0f}s", flush=True)
