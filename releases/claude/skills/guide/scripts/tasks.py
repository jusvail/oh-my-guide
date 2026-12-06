#!/usr/bin/env python3
"""Keep a project's .tasks/ ledger: the task files are the record, and this tool does the bookkeeping.

usage: tasks.py index [--check]          write .tasks/index.md from the open tasks (--check: exit 1 if it is stale)
       tasks.py brief                    the active and ready tasks' Current state and what awaits the user
       tasks.py list [--all]             open tasks, one line each (--all: the archive too)
       tasks.py show <id> [section]      a task, or one of its sections (e.g. "Current state")
       tasks.py find <text>              lines of open and archived tasks holding the text (case ignored)
       tasks.py new <slug> [goal]        a new designing task from the template, dated today
       tasks.py set <id> <status> [--awaiting user|<task-id> [note]]
                                         change a task's status (a terminal one archives it); --awaiting marks what it
                                         waits for, until the next change
       tasks.py archive <id> [status]    end a task (completed unless given) and move it to archive/YYYY-MM/
       tasks.py waiting                  the tasks awaiting the user or another task
       tasks.py commit <id> [-m message] stage the paths that became dirty while the task was active, its file and
                                         the index; with -m also commit them
       tasks.py doctor                   records that have drifted: size, Current state length, stale dates, the index

A task is .tasks/open/<id>.md with a frontmatter of `key: value` lines between `---` lines (lists as [a, b]): id,
status (designing, ready, active, blocked; then completed, cancelled, superseded), queue (current, deferred),
depends_on, created, updated, and optionally goal (the index's line), paths (globs it expects to change), awaiting
(user or a task id) with awaiting_note, and verified (the date its outside facts were last checked).
"""

import datetime
import fnmatch
import os
import re
import subprocess
import sys
import tempfile

OPEN = ("active", "blocked", "ready", "designing")
TERMINAL = ("completed", "cancelled", "superseded")
GOAL_LENGTH = 100
BRIEF_LINES = 3
BRIEF_LIMIT = 2000
TASK_SIZE = 8 * 1024
STATE_LINES = 10
VERIFIED_DAYS = 30
STALE_ACTIVE_DAYS = 14


class Task:
    """One task file: its frontmatter, its body and its sections by heading."""

    def __init__(self, path):
        self.path = path
        self.id = os.path.basename(path)[:-3]
        text = read(path)
        match = re.match(r"---\n(.*?)\n---\n?", text, re.S)
        self.front = {}
        if match:
            for line in match.group(1).splitlines():
                key, _, value = line.partition(":")
                if key.strip():
                    self.front[key.strip()] = value.strip()
        self.body = text[match.end():] if match else text
        self.text = text

    @property
    def status(self):
        return self.front.get("status", "designing")

    @property
    def queue(self):
        return self.front.get("queue", "current")

    def section(self, name):
        """A section's text under its `## name` heading, without the heading, or None."""
        match = re.search(r"^#{1,3} " + re.escape(name) + r"\s*\n(.*?)(?=^#{1,3} |\Z)", self.body, re.S | re.M | re.I)
        return match.group(1).strip() if match else None

    def goal(self):
        """The index's line: the goal field, else the Goal section's first sentence, cut to about 100 characters."""
        goal = self.front.get("goal") or first_sentence(self.section("Goal") or "")
        return cut(goal, GOAL_LENGTH)

    def items(self, key):
        value = self.front.get(key, "").strip()
        value = value[1:-1] if value.startswith("[") and value.endswith("]") else value
        return [item.strip().strip("'\"") for item in value.split(",") if item.strip()]

    def write(self, front):
        """Rewrite the frontmatter in its order, keys that are new at the end; an empty value removes its key."""
        lines = []
        for key, value in list(self.front.items()) + [(k, v) for k, v in front.items() if k not in self.front]:
            value = front.get(key, value)
            if value != "":
                lines.append(f"{key}: {value}")
        replace(self.path, "---\n" + "\n".join(lines) + "\n---\n" + self.body.lstrip("\n"))
        self.__init__(self.path)


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def replace(path, text):
    """Write a file whole: a temporary file beside it, then a rename, so no reader sees it half written."""
    directory = os.path.dirname(path) or "."
    handle, temporary = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".md")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            file.write(text)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    except BaseException:
        if os.path.exists(temporary):
            os.remove(temporary)
        raise


def first_sentence(text):
    text = " ".join(line.strip() for line in text.split("\n\n")[0].splitlines())
    match = re.match(r"(.+?[.!?])(\s|$)", text)
    return match.group(1) if match else text


def cut(text, length):
    text = " ".join(text.split())
    if len(text) <= length:
        return text
    return text[: length - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def today():
    return datetime.date.today().isoformat()


def days_since(value):
    try:
        return (datetime.date.today() - datetime.date.fromisoformat(value[:10])).days
    except ValueError:
        return None


def root():
    """The directory holding .tasks/, from here upward, or None."""
    here = os.path.abspath(os.getcwd())
    while True:
        if os.path.isdir(os.path.join(here, ".tasks")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def ledger():
    base = root()
    if base is None:
        sys.exit("tasks: no .tasks/ here or above")
    return base, os.path.join(base, ".tasks")


def open_tasks(tasks):
    folder = os.path.join(tasks, "open")
    if not os.path.isdir(folder):
        return []
    found = [Task(os.path.join(folder, name)) for name in sorted(os.listdir(folder)) if name.endswith(".md") and not name.startswith(".")]
    # Awaiting the user is its own group after blocked: nothing moves until the user answers.
    order = {status: place for place, status in enumerate(OPEN)}
    order["awaiting"] = order["blocked"] + 0.5
    return sorted(found, key=lambda task: (task.queue != "current", order["awaiting"] if awaits_user(task) else order.get(task.status, len(OPEN)), task.id))


def archived_tasks(tasks):
    folder = os.path.join(tasks, "archive")
    found = []
    for directory, _, names in os.walk(folder):
        found += [Task(os.path.join(directory, name)) for name in sorted(names) if name.endswith(".md")]
    return found


def find_task(tasks, task_id, archived=False):
    for task in open_tasks(tasks) + (archived_tasks(tasks) if archived else []):
        if task.id == task_id or task.front.get("id") == task_id:
            return task
    sys.exit(f"tasks: no open task {task_id}")


def awaits_user(task):
    return task.front.get("awaiting") == "user"


def shown_status(task):
    awaiting = task.front.get("awaiting")
    if awaiting == "user":
        return "awaiting user"
    return f"{task.status}, awaiting {awaiting}" if awaiting else task.status


def index_text(tasks):
    rows = "".join(
        f"| [{task.id}](open/{task.id}.md) | {shown_status(task)} | {task.queue} | {task.goal().replace('|', '/')} |\n"
        for task in open_tasks(tasks)
    )
    return (
        "# Tasks\n\nOpen tasks, current queue first; finished ones are in `archive/`. Generated by `tasks.py index`: "
        "edit the task files, not this list.\n\n| Task | Status | Queue | Goal |\n| --- | --- | --- | --- |\n" + rows
    )


def write_index(tasks):
    path = os.path.join(tasks, "index.md")
    text = index_text(tasks)
    if not os.path.exists(path) or read(path) != text:
        replace(path, text)


def git(base, *arguments):
    result = subprocess.run(["git", "-C", base, *arguments], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def dirty(base):
    """The uncommitted paths (tracked changes and untracked files), relative to the repository's top."""
    listing = git(base, "status", "--porcelain", "--untracked-files=all", "-z")
    if listing is None:
        return set()
    paths, entries = set(), listing.split("\0")
    index = 0
    while index < len(entries):
        entry = entries[index]
        if len(entry) > 3 and not entry[3:].startswith(".tasks/runtime/"):
            paths.add(entry[3:])
            if entry[0] in "RC":
                # A rename's source follows it; its removal belongs to the same change.
                index += 1
                if entry[0] == "R" and index < len(entries):
                    paths.add(entries[index])
        index += 1
    return paths


def matched(patterns, files):
    return {path for path in files for pattern in patterns if fnmatch.fnmatch(path, pattern) or path.startswith(pattern.rstrip("/") + "/")}


def touched(task, files):
    """The files a task's `paths:` globs match, plus its literal paths that do not exist yet."""
    patterns = task.items("paths")
    return matched(patterns, files) | {pattern for pattern in patterns if not any(ch in pattern for ch in "*?[")}


def note(tasks, name, paths):
    """Write a dirty-set note under the gitignored .tasks/runtime/."""
    runtime = os.path.join(tasks, "runtime")
    os.makedirs(runtime, exist_ok=True)
    if not os.path.exists(os.path.join(runtime, ".gitignore")):
        replace(os.path.join(runtime, ".gitignore"), "*\n")
    replace(os.path.join(runtime, name), "\n".join(sorted(paths)) + "\n")


def warn_overlap(base, tasks, task):
    """Say, without refusing, where a starting task's paths meet another active task or uncommitted files."""
    uncommitted = dirty(base)
    files = set((git(base, "ls-files") or "").split("\n")) | uncommitted
    mine = touched(task, files)
    for other in open_tasks(tasks):
        if other.id != task.id and other.status == "active":
            shared = sorted(mine & touched(other, files))
            if shared:
                print(f"tasks: warning: {task.id} shares paths with active {other.id}: {', '.join(shared[:5])}", file=sys.stderr)
    shared = sorted(mine & uncommitted)
    if shared:
        print(f"tasks: warning: {task.id} paths already uncommitted: {', '.join(shared[:5])}", file=sys.stderr)


# Commands


def command_index(arguments):
    _, tasks = ledger()
    if arguments == ["--check"]:
        path = os.path.join(tasks, "index.md")
        stale = not os.path.exists(path) or read(path) != index_text(tasks)
        print("index is stale" if stale else "index is current")
        sys.exit(1 if stale else 0)
    write_index(tasks)


def command_brief(arguments):
    base = root()
    if base is None:
        return
    tasks = os.path.join(base, ".tasks")
    waiting = [task for task in open_tasks(tasks) if awaits_user(task)]
    shown = [task for task in open_tasks(tasks) if task.queue == "current" and task.status in ("active", "ready", "blocked") and not awaits_user(task)]
    if not shown and not waiting:
        return
    # Every task's line first; their Current state lines after, task by task, while the budget lasts.
    head = ["Open tasks (.tasks/, `tasks.py show <id>` for one):"]
    lines = {task.id: f"- {task.id} [{shown_status(task)}]: {cut(task.goal(), 70)}" for task in shown}
    tail = ["Awaiting the user: " + "; ".join(f"{task.id} ({task.front.get('awaiting_note') or 'see task'})" for task in waiting)] if waiting else []
    budget = BRIEF_LIMIT - len("\n".join(head + list(lines.values()) + tail))
    states = {}
    for task in shown:
        state = [line for line in (task.section("Current state") or "").splitlines() if line.strip() and not line.strip().startswith("<!--")][:BRIEF_LINES]
        block = ["    " + cut(line, 120) for line in state]
        if block and len("\n".join(block)) + 1 <= budget:
            states[task.id] = block
            budget -= len("\n".join(block)) + 1
    out = head + [line for task in shown for line in [lines[task.id]] + states.get(task.id, [])] + tail
    print("\n".join(out))


def command_list(arguments):
    _, tasks = ledger()
    for task in open_tasks(tasks):
        print(f"{task.id}  {shown_status(task)}  {task.queue}  {task.goal()}")
    if arguments == ["--all"]:
        for task in archived_tasks(tasks):
            print(f"{task.id}  {task.status}  archive  {task.goal()}")


def command_show(arguments):
    _, tasks = ledger()
    if not arguments:
        sys.exit("tasks: show <id> [section]")
    task = find_task(tasks, arguments[0], archived=True)
    if len(arguments) > 1:
        section = task.section(" ".join(arguments[1:]))
        sys.exit(f"tasks: {task.id} has no section {' '.join(arguments[1:])}") if section is None else print(section)
    else:
        print(task.text, end="")


def command_find(arguments):
    _, tasks = ledger()
    needle = " ".join(arguments).lower()
    if not needle:
        sys.exit("tasks: find <text>")
    for task in open_tasks(tasks) + archived_tasks(tasks):
        for number, line in enumerate(task.text.splitlines(), 1):
            if needle in line.lower():
                print(f"{task.id}:{number}: {cut(line.strip(), 160)}")


def command_new(arguments):
    _, tasks = ledger()
    if not arguments or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", arguments[0]):
        sys.exit("tasks: new <slug> [goal]  (slug: lowercase words joined by -)")
    task_id = datetime.date.today().strftime("%Y%m%d") + "-" + arguments[0]
    path = os.path.join(tasks, "open", task_id + ".md")
    if os.path.exists(path):
        sys.exit(f"tasks: {task_id} exists")
    here = os.path.dirname(os.path.abspath(__file__))
    template = next((candidate for candidate in (os.path.join(here, "..", "assets", "task.md"), os.path.join(here, "..", "templates", "task.md")) if os.path.exists(candidate)), None)
    text = read(template) if template else "---\nid: YYYYMMDD-short-slug\nstatus: designing\nqueue: current\ndepends_on: []\ncreated: YYYY-MM-DD\nupdated: YYYY-MM-DD\n---\n\n# Goal\n"
    text = text.replace("YYYYMMDD-short-slug", task_id).replace("YYYY-MM-DD", today())
    if len(arguments) > 1:
        text = re.sub(r"(# Goal\n)\n?", lambda match: match.group(1) + "\n" + " ".join(arguments[1:]) + "\n\n", text, count=1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    replace(path, text)
    if not os.path.exists(os.path.join(tasks, "context.md")):
        replace(os.path.join(tasks, "context.md"), "# Context\n")
    write_index(tasks)
    print(os.path.relpath(path))


def command_set(arguments):
    base, tasks = ledger()
    if len(arguments) < 2:
        sys.exit("tasks: set <id> <status> [--awaiting user|<task-id> [note]]")
    task, status = find_task(tasks, arguments[0]), arguments[1]
    if status not in OPEN + TERMINAL:
        sys.exit(f"tasks: status is one of {', '.join(OPEN + TERMINAL)}")
    if status in TERMINAL:
        archive(base, tasks, task, status)
        return
    # A state change ends a wait unless the wait is restated.
    front = {"status": status, "updated": today(), "awaiting": "", "awaiting_note": ""}
    if "--awaiting" in arguments:
        rest = arguments[arguments.index("--awaiting") + 1:]
        if not rest:
            sys.exit("tasks: --awaiting user|<task-id> [note]")
        front.update(awaiting=rest[0], awaiting_note=" ".join(rest[1:]))
    if status == "active" and task.status != "active":
        warn_overlap(base, tasks, task)
        # What was already uncommitted when the work began stays out of the task's commit.
        note(tasks, task.id + ".dirty", dirty(base))
    task.write(front)
    write_index(tasks)


def archive(base, tasks, task, status):
    task.write({"status": status, "updated": today(), "awaiting": "", "awaiting_note": ""})
    folder = os.path.join(tasks, "archive", datetime.date.today().strftime("%Y-%m"))
    os.makedirs(folder, exist_ok=True)
    destination = os.path.join(folder, task.id + ".md")
    tracked = git(base, "ls-files", "--error-unmatch", os.path.relpath(task.path, base)) is not None
    if not tracked or git(base, "mv", os.path.relpath(task.path, base), os.path.relpath(destination, base)) is None:
        os.replace(task.path, destination)
    write_index(tasks)
    if os.path.exists(os.path.join(tasks, "runtime", task.id + ".dirty")):
        note(tasks, task.id + ".done", dirty(base))
    print(os.path.relpath(destination))


def command_archive(arguments):
    base, tasks = ledger()
    if not arguments:
        sys.exit("tasks: archive <id> [status]")
    status = arguments[1] if len(arguments) > 1 else "completed"
    if status not in TERMINAL:
        sys.exit(f"tasks: an archived task is {', '.join(TERMINAL)}")
    archive(base, tasks, find_task(tasks, arguments[0]), status)


def command_waiting(arguments):
    _, tasks = ledger()
    for task in open_tasks(tasks):
        if task.front.get("awaiting"):
            print(f"{task.id}  awaiting {task.front['awaiting']}: {task.front.get('awaiting_note', '')}")


def command_commit(arguments):
    base, tasks = ledger()
    if not arguments:
        sys.exit("tasks: commit <id> [-m message]")
    task = find_task(tasks, arguments[0], archived=True)
    start, end = (os.path.join(tasks, "runtime", task.id + suffix) for suffix in (".dirty", ".done"))
    before = set(read(start).split("\n")) if os.path.exists(start) else set()
    now = dirty(base)
    # Paths that became dirty only after the task ended belong to later work.
    window = set(read(end).split("\n")) & now if os.path.exists(end) else now
    # Of the ledger, only this task's file (both places, for an archive move) and the index; other tasks' files are
    # their own commits' business.
    own = (task.path, os.path.join(tasks, "open", task.id + ".md"), os.path.join(tasks, "index.md"))
    ledger_paths = {os.path.relpath(path, base) for path in own}
    records = os.path.relpath(tasks, base) + "/"
    paths = sorted({path for path in window - before if not path.startswith(records)} | (ledger_paths & now))
    if not paths:
        sys.exit(f"tasks: nothing of {task.id} to stage")
    # A removal already staged (a git mv's source) is committed but cannot be added again.
    indexed = set((git(base, "ls-files", "-z", "--", *paths) or "").split("\0"))
    staged = [path for path in paths if path in indexed or os.path.lexists(os.path.join(base, path))]
    if staged and git(base, "add", "-A", "--", *staged) is None:
        sys.exit("tasks: git add failed")
    print("\n".join(paths))
    if "-m" in arguments:
        message = " ".join(arguments[arguments.index("-m") + 1:])
        if git(base, "commit", "-m", message, "--", *paths) is None:
            sys.exit("tasks: git commit failed")


def command_doctor(arguments):
    _, tasks = ledger()
    problems = []
    for task in open_tasks(tasks):
        if len(task.text.encode()) > TASK_SIZE:
            problems.append(f"{task.id}: {len(task.text.encode()) / 1024:.1f} KB, over {TASK_SIZE // 1024} KB")
        state = [line for line in (task.section("Current state") or "").splitlines() if line.strip()]
        if len(state) > STATE_LINES:
            problems.append(f"{task.id}: Current state has {len(state)} lines, over {STATE_LINES}")
        if task.status not in OPEN:
            problems.append(f"{task.id}: status {task.status} in open/")
        if task.front.get("verified") and (days_since(task.front["verified"]) or 0) > VERIFIED_DAYS:
            problems.append(f"{task.id}: outside facts verified {task.front['verified']}, over {VERIFIED_DAYS} days ago")
        if task.status == "active" and not task.front.get("awaiting") and (days_since(task.front.get("updated", "")) or 0) > STALE_ACTIVE_DAYS:
            problems.append(f"{task.id}: active, not updated since {task.front.get('updated')}")
    for task in archived_tasks(tasks):
        if task.status in OPEN:
            problems.append(f"{task.id}: status {task.status} in archive/")
    path = os.path.join(tasks, "index.md")
    if not os.path.exists(path) or read(path) != index_text(tasks):
        problems.append("index.md: stale (run `tasks.py index`)")
    print("\n".join(problems) or "No drift found.")
    sys.exit(1 if problems else 0)


COMMANDS = {
    "index": command_index, "brief": command_brief, "list": command_list, "show": command_show, "find": command_find,
    "new": command_new, "set": command_set, "archive": command_archive, "waiting": command_waiting,
    "commit": command_commit, "doctor": command_doctor,
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    COMMANDS[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    main()
