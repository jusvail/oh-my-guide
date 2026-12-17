#!/usr/bin/env python3
"""Make handoff, not auto-compaction, the way a long session continues.

Usage (install.sh --handoff-guard writes these commands with N; they read their runtime's JSON on stdin):
       context.py statusline --warn N  Claude Code status line: context used, and a /handoff recommendation from N%
       context.py precompact           Claude Code PreCompact hook: block automatic compaction while /handoff runs
       context.py prompt --warn N      Codex UserPromptSubmit hook: from N% warn once per session to hand off

Auto-compaction stays on as the fallback: only a running /handoff holds it off, and only in Claude Code, whose
PreCompact hook can skip a compaction without ending the turn. Stdlib only.
"""

import json
import sys
import time

# Codex: the warning names itself, so a session's rollout shows whether it was already given.
CODEX_MARK = "[oh-my-guide context]"


def read_lines(path, tail=None):
    """The file's lines, or only those in its last `tail` bytes (the first, likely partial, line dropped)."""
    try:
        with open(path, "rb") as file:
            if tail is not None and file.seek(0, 2) > tail:
                file.seek(-tail, 2)
                file.readline()
            else:
                file.seek(0)
            for line in file:
                yield line.decode("utf-8", errors="replace")
    except OSError:
        return


def statusline(event, warn):
    used = (event.get("context_window") or {}).get("used_percentage")
    if used is None:
        return
    line = f"context {round(used)}%"
    if used >= warn:
        line += " · run /handoff, then continue in a fresh session"
    print(line)


def typed_prompt(transcript, prompt_id):
    """The text the user typed for this prompt (not a tool result or a Skill's expanded body), or None. The prompt is
    among the transcript's last entries, so only its tail is read."""
    for line in read_lines(transcript, tail=1 << 20):
        if prompt_id not in line:
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") != "user" or entry.get("isMeta") or entry.get("promptId") != prompt_id:
            continue
        content = (entry.get("message") or {}).get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list) and content and all(part.get("type") == "text" for part in content):
            return "".join(part.get("text", "") for part in content)
    return None


def precompact(event):
    if event.get("trigger") != "auto" or not event.get("prompt_id"):
        return
    # Claude Code writes the prompt to the transcript while this hook runs, so give it a moment to land.
    for _ in range(30):
        text = typed_prompt(event.get("transcript_path") or "", event["prompt_id"])
        if text is not None:
            break
        time.sleep(0.1)
    if text and "<command-name>/handoff</command-name>" in text:
        print(json.dumps({
            "decision": "block",
            "reason": "A handoff is writing this conversation into the task files; auto-compaction resumes after it.",
        }))


def prompt(event, warn):
    tokens = window = None
    for line in read_lines(event.get("transcript_path") or ""):
        if CODEX_MARK in line:
            return
        if '"token_count"' not in line:
            continue
        try:
            info = (json.loads(line).get("payload") or {}).get("info") or {}
        except ValueError:
            continue
        if info.get("last_token_usage") and info.get("model_context_window"):
            tokens, window = info["last_token_usage"].get("input_tokens"), info["model_context_window"]
    if not tokens or not window or tokens * 100 < warn * window:
        return
    share = round(tokens * 100 / window)
    message = (f"{CODEX_MARK} Context is {share}% full. Run `$oh-my-guide handoff`, then continue in a new session, "
               "before auto-compaction summarizes this conversation.")
    print(json.dumps({
        "systemMessage": message,
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": f"{message} Answer the user's request, then end your reply with this recommendation.",
        },
    }))


def main(argv):
    if not argv or argv[0] not in ("statusline", "precompact", "prompt"):
        sys.exit(__doc__)
    warn = None
    if len(argv) == 3 and argv[1] == "--warn" and argv[2].isdigit():
        warn = int(argv[2])
    if (warn is None) != (argv[0] == "precompact") or len(argv) not in (1, 3):
        sys.exit(__doc__)
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    if argv[0] == "statusline":
        statusline(event, warn)
    elif argv[0] == "precompact":
        precompact(event)
    else:
        prompt(event, warn)


if __name__ == "__main__":
    main(sys.argv[1:])
