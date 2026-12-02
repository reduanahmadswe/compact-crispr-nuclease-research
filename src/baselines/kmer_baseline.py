"""k-mer composition features: the transparent lower bound.

If a protein language model cannot beat amino-acid k-mer frequencies under the
same split, the representation is not contributing anything a count vector does
not already carry. Reporting this floor is what makes a PLM result meaningful.
"""
from __future__ import annotations

from itertools import product
from typing import Dict, List, Sequence

import numpy as np

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"


def kmer_vocabulary(k: int = 3) -> Dict[str, int]:
    if k < 1:
        raise ValueError("k must be >= 1")
    return {"".join(p): i for i, p in enumerate(product(AMINO_ACIDS, repeat=k))}


def kmer_features(sequences: Sequence[str], k: int = 3,
                  vocabulary: Dict[str, int] | None = None) -> np.ndarray:
    """Row-normalised k-mer frequency matrix of shape (n_sequences, |vocab|)."""
    vocabulary = vocabulary or kmer_vocabulary(k)
    matrix = np.zeros((len(sequences), len(vocabulary)), dtype=np.float32)
    for row, seq in enumerate(sequences):
        for i in range(len(seq) - k + 1):
            index = vocabulary.get(seq[i:i + k])
            if index is not None:
                matrix[row, index] += 1.0
    totals = matrix.sum(axis=1, keepdims=True)
    np.divide(matrix, np.maximum(totals, 1.0), out=matrix)
    return matrix
