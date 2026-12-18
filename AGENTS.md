# ClimaSense agent instructions

Use English. Never expose secrets, order or pay. Follow the assigned scope and
permissions. This file is also loaded automatically for independent reviewers.
Public manufacturer datasheets, drawings, application notes and supplier part
or footprint records may be downloaded without asking within the assignment.
Send only part numbers or document names. Respect blind-review isolation and
any explicit offline or read-only limits. This never permits project uploads.
Keep engineering facts, decisions and review history in the project guide and docs.

## Private review assignments

Only for an explicitly assigned blind review, isolation probe or independent task
restricted to supplied inputs, follow the private brief without opening the project
guide, repository, other agents' inputs or earlier reports. Use only authorized
inputs, primary sources and the designated result path. Report any inherited
engineering hints or prior conclusions before assessing the supplied material.
An isolation probe reads no files and uses no tools.

## All other work, including review leads

Read [PROJECT.md](PROJECT.md) in full before working. Its project rules, approvals,
commands and workflow instructions are mandatory. This also applies after a restart.

For an `engineering-loop` or `preorder-check` lead, first locate `refs/heads/main` using
`git worktree list --porcelain`. Read the guide and workflow from that local
checkout and use its committed candidate, even when launched elsewhere.
Stop as incomplete if local main cannot be verified.
