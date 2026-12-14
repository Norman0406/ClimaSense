---
name: preorder-check
description: Unattended, extra-high-effort pre-order check of ClimaSense revision 2.0 (blind review against the makers' documents, fixes committed on main, order files regenerated, GO / NO-GO report). With the argument `delta` it reviews only what changed since an earlier run. Run it only when Norman types /preorder-check.
argument-hint: "[delta [<base run date>]]"
disable-model-invocation: true
---

The skill is shared with other coding agents and lives in `.agents/skills/preorder-check/`. Read
`.agents/skills/preorder-check/SKILL.md` and follow it, with the arguments given here; for this
agent use the "Claude Code" section of `.agents/skills/preorder-check/runtimes.md`. Read the
skill's other files from that folder.
