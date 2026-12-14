---
name: review-fix
description: Explicit independent review of Rev 2.0 with bounded material corrections only. Supports since mode. Does not certify order readiness. Run only when Norman invokes review-fix by name.
argument-hint: "[since <commit|date>]"
disable-model-invocation: true
---

The skill is shared with other coding agents and lives in `.agents/skills/review-fix/`. Read
`.agents/skills/review-fix/SKILL.md` and follow it, with the arguments given here; for this agent
use the "Claude Code" section of `.agents/skills/preorder-check/runtimes.md` only for how to start
subagents (the review-fix skill says which settings they take).
