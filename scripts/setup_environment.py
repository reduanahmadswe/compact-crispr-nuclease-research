"""Report whether the Python packages and external binaries this project needs are present.

Checks only; installs nothing. Exit code 1 if a required Python package is
missing, 0 otherwise (missing external binaries are warnings, because several
pipeline stages can run on Colab instead).
"""
from __future__ import annotations

import importlib
import shutil
import sys

REQUIRED_PY = ["numpy", "pandas", "matplotlib", "sklearn", "Bio", "yaml", "requests"]
OPTIONAL_PY = ["torch", "transformers", "esm", "seaborn", "statsmodels", "pyarrow"]
EXTERNAL = {
    "mmseqs": "homology-aware clustering (no native Windows build - use WSL2 or Colab)",
    "blastp": "BLASTp top-hit baseline",
    "makeblastdb": "BLASTp database construction",
    "hmmbuild": "de-novo profile HMM construction",
    "hmmsearch": "profile HMM scoring",
    "mafft": "multiple alignment feeding hmmbuild",
}


def check() -> int:
    missing_required = []
    print(f"Python {sys.version.split()[0]}\n")
    print("Required Python packages")
    for module in REQUIRED_PY:
        try:
            importlib.import_module(module)
            print(f"  [ok]      {module}")
        except ImportError:
            print(f"  [MISSING] {module}")
            missing_required.append(module)
    print("\nOptional Python packages (needed only for GPU embedding extraction)")
    for module in OPTIONAL_PY:
        try:
            importlib.import_module(module)
            print(f"  [ok]      {module}")
        except ImportError:
            print(f"  [absent]  {module}")
    print("\nExternal binaries")
    for binary, purpose in EXTERNAL.items():
        mark = "[ok]     " if shutil.which(binary) else "[absent] "
        print(f"  {mark} {binary:12s} - {purpose}")
    if missing_required:
        print(f"\nInstall the missing required packages: pip install -r requirements.txt")
        return 1
    print("\nAll required Python packages are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(check())
