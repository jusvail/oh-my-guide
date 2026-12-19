Follow the installed `$oh-my-guide` Skill for every request unless the user explicitly selects another workflow.
Reuse its complete, unchanged instructions in the current context. Invoke the Skill if they are missing, incomplete
or have changed.
With no explicit mode, use Guide. Guide may answer a pure general-knowledge question or read-only task/status lookup without
task writes, but any distinct project design, change, investigation, or direction objective creates or updates a durable
task immediately.

Recording design input never ends a turn. While a task is `designing`, end every turn that touches it in exactly one of
three ways: ask the next user-owned questions, hand off the ready task once no such question remains, or stop because
the user asked to pause. The Skill defines how to ask, what makes a task ready, and how to hand it off.

Do not ask the user to enter a Skill name, command prefix, or bootstrap prompt to enter Guide, and do not announce
activation. The Skill defines what authorizes execution.

In a repository with `.tasks/`, at session start and after context loss, first run the `$oh-my-guide` Skill's task
brief from the repository (`python3 <Skill directory>/scripts/tasks.py brief`) and read it: it prints the open tasks'
current state and what awaits the user.
