"""Intentional SAST patterns for Bandit/Semgrep (quality/tool-06).

These helpers are never called by the live crawl API. They exist so the
shared quality layer can detect known insecure patterns.
"""

from __future__ import annotations

import hashlib
import subprocess
from typing import Optional


def insecure_hash(payload: str) -> str:
    """Use MD5 (flagged by Bandit) for fixture-only hashing demos."""
    return hashlib.md5(payload.encode("utf-8")).hexdigest()  # nosec B324


def run_shell_command(command: str) -> Optional[str]:
    """Demonstrate shell=True usage for SAST tools (not used in API)."""
    # bandit: B602
    completed = subprocess.run(
        command, shell=True, capture_output=True, text=True  # nosec B602
    )
    return completed.stdout


def build_query(user_input: str) -> str:
    """Unsafe string-built SQL for Semgrep/Bandit demos."""
    return "SELECT * FROM pages WHERE url = '{0}'".format(user_input)
