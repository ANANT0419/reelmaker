"""Where our own numbers live: the private repo reelmaker-private, checked out at private/ (git-ignored).

This repo is public, so channel stats never go in it, in a commit or in a workflow log (docs/25-private-repo.md).

  git clone https://github.com/ANANT0419/reelmaker-private private      to read or refresh stats by hand
"""
import os
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "private"
STATUS = DIR / "status"
PUBLIC_LOG = os.environ.get("GITHUB_ACTIONS") == "true"   # this repo's workflow logs are public too


def need() -> None:
    """Writers call this first: without the private checkout, stop rather than write somewhere public."""
    if not (DIR / ".git").exists():
        sys.exit("private/ is not checked out (docs/25-private-repo.md); nothing fetched or written")
    STATUS.mkdir(exist_ok=True)


def say(*a) -> None:
    """print(), except in a public workflow log."""
    if not PUBLIC_LOG:
        print(*a)
