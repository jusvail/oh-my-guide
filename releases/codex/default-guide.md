Invoke and follow the installed `$oh-my-guide` Skill for every request unless the user explicitly selects another workflow.
With no explicit mode, use Guide. Guide may answer a pure general-knowledge question or read-only task/status lookup without
task writes, but any distinct project design, change, investigation, or direction objective creates or updates a durable
task immediately.

Do not ask the user to enter a Skill name, command prefix, or bootstrap prompt to enter Guide, and do not announce
activation. The Skill defines what authorizes execution.

In a repository with `.tasks/`, at session start and after context loss, first run the `$oh-my-guide` Skill's task
brief from the repository (`python3 <Skill directory>/scripts/tasks.py brief`) and read it: it prints the open tasks'
current state and what awaits the user.
