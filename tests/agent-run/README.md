# Agent runs, 22 December 2026

Two agents got a copy of `example-graph/` and the same five tasks, in `prompt.md`. Before the runs, one reference in the journal of 4 January was changed to an id that does not exist (`…0004` became `…0008`).

| Agent | Rules from | Check before | Check after |
| --- | --- | --- | --- |
| Claude Code, Claude Sonnet 5.6 | `SKILL.md` | 1 error | 0 errors |
| Antigravity CLI, Gemini 4 Neon (XHigh) | `AGENTS.md` | 1 error | 0 errors |

Each folder has the script output and the full diff. The files after each run were also read with the parser from Logseq 0.10.9, which found every reference and id.

This was the second Claude run. In the first one the permission settings stopped the agent from starting the script. Its edits were the same, apart from the new random id and the wording of the journal notes.

These are small tasks on a tiny graph. They show that the rules can be followed, not that an agent will never make a mistake.
