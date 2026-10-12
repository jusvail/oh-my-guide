#!/usr/bin/env python3
"""List the other Claude Code sessions working in this repository, or wait until none is busy.

Usage: sessions.py          print each busy session, one per line
       sessions.py --wait   exit once no other session has been busy for two consecutive checks
"""

import json
import os
import subprocess
import sys
import time

POLL_SECONDS = 15


def git_root(path):
    result = subprocess.run(["git", "-C", path, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def busy_sessions(root, me):
    listing = subprocess.run(["claude", "agents", "--json"], capture_output=True, text=True, check=True)
    busy = []
    for session in json.loads(listing.stdout):
        if session.get("sessionId") == me or not session.get("cwd") or git_root(session["cwd"]) != root:
            continue
        # A background session's status flickers while it works; its state does not.
        if session.get("kind") == "background":
            working = session.get("state") == "working"
        else:
            working = session.get("status") == "busy"
        if working:
            short_id = session.get("id") or session.get("sessionId", "")[:8]
            busy.append(f"{session.get('name') or short_id} ({session.get('kind')}, {short_id})")
    return busy


def main():
    if sys.argv[1:] not in ([], ["--wait"]):
        sys.exit(__doc__)
    root = git_root(".")
    if root is None:
        sys.exit("sessions.py: not inside a git repository")
    me = os.environ.get("CLAUDE_CODE_SESSION_ID")

    if not sys.argv[1:]:
        for line in busy_sessions(root, me):
            print(line)
        return

    clear_checks = 0
    while clear_checks < 2:
        clear_checks = 0 if busy_sessions(root, me) else clear_checks + 1
        if clear_checks < 2:
            time.sleep(POLL_SECONDS)
    print("No other session in this repository is busy.")


if __name__ == "__main__":
    main()
