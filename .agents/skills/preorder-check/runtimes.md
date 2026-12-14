# Runtimes

The skill's other files name no agent product. This page maps them onto the agent you run in. Use
your agent's section only. If your agent is not here, or a section's "Not chosen yet" applies to a
role your run needs, stop with Review incomplete "review not independent" before phase 0 changes anything.

What every section must give:

- **Start:** how Norman starts the run and how its arguments (`delta`, a base date) reach you.
- **Subagents:** how to start a fresh agent with its own model and effort, several at once, each
  with only its brief (not a copy of your conversation).
- **M1, M2, M3:** the real models behind `agents.md`'s roles. M1 and M2 must differ.
- **E-max, E-high, E-std:** the real effort levels, highest first.
- **kicad-happy:** where its skills come from.
- **Staying awake** and **commit attribution**, where the agent has them.

## Claude Code

- **Start:** Norman types `/preorder-check` or `/preorder-check delta [<date>]` in a session on
  Claude Fable 5.2 at effort `max`. The arguments are the text after the name. Claude Code finds
  the skill through `.claude/skills/preorder-check/SKILL.md`, which points here.
- **Subagents:** the Agent tool, `subagent_type` general-purpose (never `fork`), with `model` and
  `effort` set on every call; start the agents of one phase in one message so they run in parallel.
- **M1** `fable`, **M2** `opus`, **M3** `sonnet` (the run as tuned on 2026-12-12).
- **E-max** `max`, **E-high** `xhigh`, **E-std** `high`.
- **kicad-happy:** the Claude Code plugin `kicad-happy`, enabled in `.claude/settings.json`; its skills
  are `kicad-happy:kicad`, `kicad-happy:emc`, `kicad-happy:spice`, `kicad-happy:lcsc`,
  `kicad-happy:datasheets`, loaded with the Skill tool.
- **Staying awake:** `mcp__ccd_host__request_keep_awake` if the tool exists.
- **Commit attribution:** the co-author line the session's instructions give.

## Codex

- **Start:** Norman types `$preorder-check` or `$preorder-check delta [<date>]`, or picks it in
  `/skills`. The arguments are the words after the skill's name in his message. Codex finds the skill
  in `.agents/skills/preorder-check/`; `agents/openai.yaml` keeps Codex from starting it on its own.
- **Subagents:** Codex's subagents (`spawn_agent`), each spawned fresh with its brief, with the model
  and reasoning effort set on the spawn. If the spawn tool of your session offers no model or effort
  field, define one custom agent per role in `.codex/agents/` (a TOML file with `model` and
  `model_reasoning_effort`) and ask Norman to add them before the run: they are configuration, not
  part of the run. Codex has been reported to ignore a subagent's configured model and effort on
  Windows (openai/codex issue 19399): check in each subagent's activity which model and effort it
  really ran on and record that in `STATE.md`. If M1 and M2 cannot be made to differ, the review is
  not independent: Review incomplete.
- **M1** `gpt-6.3-astra`, **M2** `gpt-6.2-sol`, **M3** `gpt-6-luna` (chosen 2026-12-14 from Codex's
  models page: Astra "for the hardest end-to-end work", Sol for everyday work and OpenAI's suggested
  model for everyday subagents, Luna "our most efficient model for focused, high-volume tasks"). The
  run itself is on M1. If your picker lacks one of them, take the nearest model of the same line
  (Astra, Sol, Luna) and record it in `STATE.md`; M1 and M2 must still differ.
- **E-max** `max`, **E-high** `xhigh`, **E-std** `high` (the configuration values of Max, Extra High
  and High); the run itself at `max`. Never `ultra`: it starts subagents of its own, outside this
  skill's briefs. Which models accept `max` and `xhigh` is not published (only that Luna goes up to
  Max): if a level is refused, the highest accepted, as `agents.md` says.
- **kicad-happy:** look for installed skills under `~/.agents/skills/` or the local plugin
  `~/.claude/plugins/cache/kicad-happy/kicad-happy/<version>/skills/`. Use a single
  installed version, read the relevant skill before running its scripts and record the
  path and version. Record missing tools or failed analyses as gaps. Never install tools.
- **Staying awake:** no tool; the computer must not sleep during the run (Norman's to arrange).
- **Commit attribution:** none unless Codex's instructions give one.
