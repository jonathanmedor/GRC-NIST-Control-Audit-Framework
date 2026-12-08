"""Convenience entry point to run the NIST Control Audit Framework without installing."""

from __future__ import annotations

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from nist_audit_framework.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
