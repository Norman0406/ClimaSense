"""Resolve and verify the local main checkout before a pre-order run."""

import argparse
import json
import os
from pathlib import Path
import subprocess


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args]).rstrip(b"\n")


def resolve_main(expected=None):
    root = Path.cwd()
    records = git(root, "worktree", "list", "--porcelain", "-z").split(b"\0\0")
    paths = [os.fsdecode(record.split(b"\0", 1)[0].removeprefix(b"worktree "))
             for record in records if b"branch refs/heads/main" in record.split(b"\0")]
    if len(paths) != 1:
        raise ValueError("Expected exactly one local main worktree")
    main = Path(paths[0]).resolve(strict=True)
    if not main.samefile(os.fsdecode(git(main, "rev-parse", "--show-toplevel"))):
        raise ValueError("Unexpected worktree root")
    if git(main, "symbolic-ref", "HEAD") != b"refs/heads/main":
        raise ValueError("Main worktree changed branch")
    sha = git(root, "rev-parse", "--verify", "refs/heads/main").decode("ascii")
    if git(main, "rev-parse", "HEAD").decode("ascii") != sha or (expected and expected != sha):
        raise ValueError(f"Candidate mismatch. Local main is {sha}")
    return {"root": str(main), "branch": "refs/heads/main", "sha": sha}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", help="Full candidate SHA recorded in STATE.md")
    try:
        print(json.dumps(resolve_main(parser.parse_args().expected)))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Review incomplete. {error}\n")
