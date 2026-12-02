"""Download UniProtKB family sets and record full provenance.

Every download writes a manifest entry containing the exact query, the resolved
request URL, the UniProt release reported by the server, the retrieval
timestamp and the sha256 of the payload. Without that record the counts in
analysis/dataset_feasibility.csv cannot be audited later.
"""
from __future__ import annotations

import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
if _ROOT not in _sys.path:
    _sys.path.insert(0, _ROOT)   # allow `python src/<pkg>/<module>.py` from the repo root

import argparse
import datetime
import hashlib
import json
import os
import time
from typing import Any, Dict

import requests

from src.config import add_common_args, load_config

RETRY_STATUS = {429, 500, 502, 503, 504}


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch(url: str, params: Dict[str, Any], dest: str, max_retries: int = 5) -> Dict[str, Any]:
    """GET `url` into `dest`, retrying transient failures with linear backoff.

    Returns a provenance record. Raises RuntimeError if every attempt failed,
    so a partial dataset is never silently accepted.
    """
    last = None
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, params=params, timeout=900)
        except requests.RequestException as exc:          # network-level failure
            last = f"{type(exc).__name__}: {exc}"
            time.sleep(5 * attempt)
            continue
        if response.status_code == 200:
            os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
            with open(dest, "w", encoding="utf-8") as handle:
                handle.write(response.text)
            return {
                "url": response.url,
                "http_status": 200,
                "uniprot_release": response.headers.get("X-UniProt-Release"),
                "release_date": response.headers.get("X-UniProt-Release-Date"),
                "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "bytes": os.path.getsize(dest),
                "sha256": _sha256(dest),
                "attempts": attempt,
            }
        last = f"HTTP {response.status_code}"
        if response.status_code not in RETRY_STATUS:
            break
        time.sleep(5 * attempt)
    raise RuntimeError(f"Download failed for {dest!r} after {max_retries} attempts: {last}")


def download_families(cfg: Dict[str, Any], out_dir: str | None = None) -> Dict[str, Any]:
    """Download the TSV metadata and FASTA sequences for every configured family."""
    up = cfg["uniprot"]
    out_dir = out_dir or cfg["paths"]["raw"]
    manifest: Dict[str, Any] = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source": "UniProtKB REST",
        "families": {},
    }
    for name, query in up["families"].items():
        entry = {"query": query, "files": {}}
        tsv = os.path.join(out_dir, f"{name}.tsv")
        entry["files"]["tsv"] = fetch(up["stream_url"],
                                      {"query": query, "format": "tsv", "fields": up["tsv_fields"]},
                                      tsv)
        fasta = os.path.join(out_dir, f"{name}.fasta")
        entry["files"]["fasta"] = fetch(up["stream_url"],
                                        {"query": query, "format": "fasta"},
                                        fasta)
        manifest["families"][name] = entry
        print(f"[fetch] {name}: tsv {entry['files']['tsv']['bytes']} B, "
              f"fasta {entry['files']['fasta']['bytes']} B", flush=True)
    return manifest


def main() -> None:
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--manifest", default=None, help="where to write the provenance manifest")
    args = parser.parse_args()
    cfg = load_config(args.config)
    out_dir = args.out or cfg["paths"]["raw"]
    manifest = download_families(cfg, out_dir)
    manifest_path = args.manifest or os.path.join(cfg["paths"]["metadata"], "download_manifest.json")
    os.makedirs(os.path.dirname(manifest_path) or ".", exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=1)
    print(f"[fetch] manifest written to {manifest_path}")


if __name__ == "__main__":
    main()
