#!/usr/bin/env python3
"""Run the repository CLI from a portable skill checkout."""

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))

from linkedin_outreach_os.cli import main  # noqa: E402

raise SystemExit(main())
