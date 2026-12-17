---
name: review-fix
description: Explicit independent review of Rev 2.0 with bounded material corrections only. Use resolve to work through reported holds unattended, or since for a change review. Does not certify order readiness. Only by explicit invocation of review-fix or its stage in engineering-loop.
argument-hint: "[resolve [ID ...] | since <commit|date>]"
disable-model-invocation: true
---

The skill is shared with other coding agents and lives in `.agents/skills/review-fix/`. Read
`.agents/skills/review-fix/SKILL.md` and follow it, with the arguments given here; for this agent
use the "Claude Code" section of `.agents/skills/preorder-check/runtimes.md` only for how to start
subagents (the review-fix skill says which settings they take).
