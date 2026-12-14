---
name: review-fix
description: Unattended independent review of ClimaSense revision 2.0 with an autonomous fix loop, lighter than the pre-order check (blind reviewers, verifiers, fixes committed on main, re-review until nothing confirmed is left; no GO / NO-GO). With `since <commit|date>` it reviews only the areas a change touched. Run it only when Norman types /review-fix.
argument-hint: "[since <commit|date>]"
disable-model-invocation: true
---

The skill is shared with other coding agents and lives in `.agents/skills/review-fix/`. Read
`.agents/skills/review-fix/SKILL.md` and follow it, with the arguments given here; for this agent
use the "Claude Code" section of `.agents/skills/preorder-check/runtimes.md` only for how to start
subagents (the review-fix skill says which settings they take).
