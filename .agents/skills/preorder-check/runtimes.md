# Runtimes

The skill's other files name no agent product. This page maps them onto the agent you run in. Use
your agent's section only. If your agent is not here, or a section's "Not chosen yet" applies to a
role your run needs, stop with Review incomplete "review not independent" before phase 0 changes anything.

What every section must give:

- **Start:** how Norman starts the run and how its arguments (`max`, `delta`, a base date) reach you.
- **Subagents:** how to start a fresh agent with its own model and effort, several at once, each
  with only its brief (not a copy of your conversation).
- **M1, M2, M3:** the real models behind `agents.md`'s roles. M1 and M2 must differ.
- **Effort:** session and subagent settings for the profiles in `agents.md`.
- **kicad-happy:** where its skills come from.
- **Staying awake** and **commit attribution**, where the agent has them.

## Claude Code

- **Start:** Use `/preorder-check [max] [delta [<date>]]` in the session's preselected model,
  Opus, Fable or Sonnet. The lead never needs another model than the one it runs on.
  Select `xhigh` for Balanced or `max` for Max. Pass the arguments after the name.
  Claude Code finds
  the skill through `.claude/skills/preorder-check/SKILL.md`, which points here.
- **Subagents:** the Agent tool, `subagent_type` general-purpose (never `fork`; M2 as below), with `model` and
  `effort` set on every call; start the agents of one phase in one message so they run in parallel.
- **M1, M2, M3** follow the session's model (Norman, 2026-12-23: no Fable credits). Read it from the
  session's own instructions and use one row for the whole run, resumed runs included:

  | Session (lead) | M1 | M2 | M3 |
  |---|---|---|---|
  | Opus 5.6 | `opus` | agent type `opus-5-5` | `sonnet` |
  | Another Opus | `opus` | `sonnet` | `sonnet` |
  | Fable (the run as tuned on 2026-12-12) | `fable` | `opus` | `sonnet` |
  | Sonnet | `sonnet` | `opus` | `sonnet` |

  `opus-5-5` is the project's own agent type (`.claude/agents/opus-5-5.md`), because the `opus` alias
  always gives the newest Opus. Start M2 with `subagent_type: opus-5-5`, set `effort`, leave `model` out:
  it would override the file. Tested 2026-12-23: the agent ran on `claude-opus-5-5`. A session only knows
  the type if the file existed when it started. In phase 0 check on the isolation probe or a one-line
  agent that M2 really runs on `claude-opus-5-5`; if not, stop and report it.

  M3 only prepares material, so it may equal M1 or M2. Any other session model: stop with Review
  incomplete. Never start an agent on `fable` from an Opus or Sonnet session. If an agent's model
  is refused, stop and report it. Never replace M1 or M2 by the other. "Another model" in the
  briefs then means the other one of M1 and M2. Record the row and each agent's model in
  `STATE.md` and the report.
- **Effort:** Use the values in `agents.md` directly (`max`, `xhigh`, `high`, `medium`).
- **kicad-happy:** the Claude Code plugin `kicad-happy`, enabled in `.claude/settings.json`; its skills
  are `kicad-happy:kicad`, `kicad-happy:emc`, `kicad-happy:spice`, `kicad-happy:lcsc`,
  `kicad-happy:datasheets`, loaded with the Skill tool.
- **Staying awake:** `mcp__ccd_host__request_keep_awake` if the tool exists.
- **Commit attribution:** the co-author line the session's instructions give.

## Codex

- **Start:** Use `$preorder-check [max] [delta [<date>]]` or pick the skill in `/skills`.
  Select Extra High for `$preorder-check` or Max for `$preorder-check max`.
  Pass the words after the name as arguments. Codex finds the skill
  in `.agents/skills/preorder-check/`; `agents/openai.yaml` keeps Codex from starting it on its own.
- **Subagents:** Codex's subagents (`spawn_agent`), each spawned with `fork_turns="none"` and only its private brief, with the model
  and reasoning effort set on the spawn. Project instructions may still be auto-loaded.
  Check the launching checkout as well as local main. If the launcher provides older
  instructions, restart in a fresh session on the verified main checkout. If the spawn tool of your session offers no model or effort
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
- **Effort:** `max`, `xhigh`, `high` and `medium` correspond to Max, Extra High, High and
  Medium. Use the role table in `agents.md` and its fallback for refused levels. Never use
  `ultra`, which starts subagents outside the skill's briefs.
- **kicad-happy:** look for installed skills under `~/.agents/skills/` or the local plugin
  `~/.claude/plugins/cache/kicad-happy/kicad-happy/<version>/skills/`. Use a single
  installed version, read the relevant skill before running its scripts and record the
  path and version. Record missing tools or failed analyses as gaps. Never install tools.
- **Staying awake:** no tool; the computer must not sleep during the run (Norman's to arrange).
- **Commit attribution:** none unless Codex's instructions give one.
