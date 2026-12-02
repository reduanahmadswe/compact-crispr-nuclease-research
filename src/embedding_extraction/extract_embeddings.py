"""Extract frozen, mean-pooled per-sequence embeddings from pretrained PLMs.

No fine-tuning happens here and none should: the study's claim is about what
frozen representations already contain. Output is sharded so a dropped Colab
session costs one shard, not the whole run.

Long sequences: ESM-2 reports max_position_embeddings = 1026 (verified
2026-12-02), i.e. ~1022 usable residues. Cas9 and Cas12a exceed that, compact
families do not, so a silent truncation would bias the comparison by class.
The policy is therefore explicit and identical for every model.
"""
from __future__ import annotations

import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
if _ROOT not in _sys.path:
    _sys.path.insert(0, _ROOT)   # allow `python src/<pkg>/<module>.py` from the repo root

import argparse
import json
import os
from typing import Dict, Iterator, List, Sequence, Tuple

import numpy as np


def iter_shards(items: Sequence[Tuple[str, str]], shard_size: int) -> Iterator[Tuple[int, List]]:
    for index, start in enumerate(range(0, len(items), shard_size)):
        yield index, list(items[start:start + shard_size])


def _chunk(seq: str, size: int) -> List[str]:
    return [seq[i:i + size] for i in range(0, len(seq), size)] or [seq]


def embed_sequences(records: Sequence[Tuple[str, str]], model_name: str,
                    max_tokens: int = 1022, policy: str = "chunk_mean",
                    device: str | None = None, batch_size: int = 8) -> Dict[str, np.ndarray]:
    """Mean-pooled embeddings keyed by accession.

    `policy='chunk_mean'` splits an over-long sequence into <=max_tokens pieces
    and averages their pooled embeddings, weighted by piece length.
    `policy='truncate'` keeps the first max_tokens residues.
    """
    try:
        import torch
        from transformers import AutoModel, AutoTokenizer
    except ImportError as exc:                       # pragma: no cover - env dependent
        raise ImportError(
            "extract_embeddings requires torch and transformers. "
            "Install them in the GPU environment (see requirements.txt)."
        ) from exc

    if policy not in {"chunk_mean", "truncate"}:
        raise ValueError(f"unknown long_sequence_policy {policy!r}")

    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name).eval().to(device)

    pieces: List[Tuple[str, str]] = []
    for acc, seq in records:
        parts = _chunk(seq, max_tokens) if policy == "chunk_mean" else [seq[:max_tokens]]
        pieces.extend((acc, part) for part in parts)

    pooled: Dict[str, List[Tuple[int, np.ndarray]]] = {}
    with torch.no_grad():
        for start in range(0, len(pieces), batch_size):
            batch = pieces[start:start + batch_size]
            encoded = tokenizer([b[1] for b in batch], return_tensors="pt",
                                padding=True, truncation=True, max_length=max_tokens + 2)
            encoded = {k: v.to(device) for k, v in encoded.items()}
            hidden = model(**encoded).last_hidden_state
            mask = encoded["attention_mask"].unsqueeze(-1).float()
            # drop BOS/EOS by relying on the attention mask only over real tokens
            summed = (hidden * mask).sum(1)
            vec = (summed / mask.sum(1).clamp(min=1)).float().cpu().numpy()
            for (acc, part), row in zip(batch, vec):
                pooled.setdefault(acc, []).append((len(part), row))

    out: Dict[str, np.ndarray] = {}
    for acc, parts in pooled.items():
        weights = np.array([p[0] for p in parts], dtype=np.float64)
        stack = np.vstack([p[1] for p in parts])
        out[acc] = (stack * (weights / weights.sum())[:, None]).sum(0).astype(np.float32)
    return out


def run(records: Sequence[Tuple[str, str]], model_name: str, out_dir: str,
        shard_size: int = 2000, **kwargs) -> str:
    """Embed with checkpointing; completed shards are skipped on re-run."""
    os.makedirs(out_dir, exist_ok=True)
    tag = model_name.replace("/", "__")
    for index, shard in iter_shards(records, shard_size):
        path = os.path.join(out_dir, f"{tag}.shard{index:04d}.npz")
        if os.path.isfile(path):
            print(f"[embed] shard {index} already present, skipping", flush=True)
            continue
        vectors = embed_sequences(shard, model_name, **kwargs)
        np.savez_compressed(path, accessions=np.array(list(vectors)),
                            embeddings=np.vstack([vectors[a] for a in vectors]))
        print(f"[embed] wrote {path} ({len(vectors)} sequences)", flush=True)
    meta = os.path.join(out_dir, f"{tag}.meta.json")
    with open(meta, "w", encoding="utf-8") as handle:
        json.dump({"model": model_name, "n_sequences": len(records),
                   "shard_size": shard_size, "kwargs": {k: str(v) for k, v in kwargs.items()}},
                  handle, indent=1)
    return out_dir


def load_embeddings(out_dir: str, model_name: str) -> Tuple[List[str], np.ndarray]:
    """Concatenate all shards of one model back into (accessions, matrix)."""
    tag = model_name.replace("/", "__")
    shards = sorted(f for f in os.listdir(out_dir) if f.startswith(tag) and f.endswith(".npz"))
    if not shards:
        raise FileNotFoundError(f"No embedding shards for {model_name!r} in {out_dir!r}.")
    accs: List[str] = []
    mats = []
    for name in shards:
        data = np.load(os.path.join(out_dir, name), allow_pickle=True)
        accs.extend(list(data["accessions"]))
        mats.append(data["embeddings"])
    return accs, np.vstack(mats)


def main() -> None:
    from src.config import add_common_args, load_config
    import pandas as pd
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--sequences", required=True, help="CSV with accession,sequence columns")
    parser.add_argument("--model", default=None, help="single model id (default: all configured)")
    args = parser.parse_args()
    cfg = load_config(args.config)
    emb = cfg["embeddings"]
    data = pd.read_csv(args.sequences)
    records = list(zip(data.accession, data.sequence))
    out_dir = args.out or os.path.join(cfg["paths"]["processed"], "embeddings")
    for model_name in ([args.model] if args.model else emb["models"]):
        run(records, model_name, out_dir, shard_size=emb["shard_size"],
            max_tokens=emb["max_tokens"], policy=emb["long_sequence_policy"])


if __name__ == "__main__":
    main()
