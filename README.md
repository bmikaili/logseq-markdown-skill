# Logseq Markdown skill for AI agents

Instructions that teach Claude Code, Codex and similar agents to edit a Logseq graph without breaking it, and a small script that finds broken block references.

Agents treat Logseq files as plain Markdown. They drop `id::` lines, change tabs to spaces or tidy up lines nobody asked about. The files still look fine, but `((block references))` stop working.

| File | What it is |
| --- | --- |
| `skills/logseq-markdown/` | The skill: `SKILL.md` and the check script |
| `AGENTS.md` | The same rules for agents that read `AGENTS.md` |
| `example-graph/` | A tiny made-up graph to try things on |
| `tests/` | Script tests and the record of two agent runs |

The rules cover Markdown file graphs in Logseq OG. Database graphs and `.org` files are out of scope.

## Install

Claude Code:

```sh
git clone https://github.com/bmikaili/logseq-markdown-skill
mkdir -p ~/.claude/skills
cp -r logseq-markdown-skill/skills/logseq-markdown ~/.claude/skills/
```

Codex and other agents that read `AGENTS.md`: copy `AGENTS.md` and `check_refs.py` into the top folder of your graph. If you already have an `AGENTS.md` there, add the text to it.

To keep the file out of your graph, add this to `logseq/config.edn`:

```clojure
:hidden ["/AGENTS.md"]
```

## Check a graph

```sh
python3 skills/logseq-markdown/scripts/check_refs.py path/to/graph
```

It needs Python 3.8 or newer and nothing else, and it only reads files.

- Errors: references to a block that does not exist, duplicate ids, ids that are not UUIDs.
- Warnings: `id::` lines and dates that Logseq ignores, tab and space bullets mixed in one file.
- The exit code is 0 without errors, 1 with errors and 2 if the folder is wrong.

Known gap: when a code block follows a `*` or `1.` list or a quote inside the same bullet, Logseq can read the code as normal text. The script does not, so it can miss a reference there. It is also stricter than Logseq in a few places, such as text right after a `SCHEDULED` line.

## Where the rules come from

They follow two guides: [how Logseq Markdown works](https://sumi.mikaili.io/logseq-markdown/?ct=agent-skill) and [using AI agents on your notes](https://sumi.mikaili.io/ai-agents/?ct=agent-skill). I checked the details against the Logseq 0.10.9 source and by running its parser on test files. Useful places in the source are `marker.cljs`, `graph_parser/property.cljs`, `graph_parser/block.cljs` and `util/block_ref.cljs`.

I make Sumi, a notes app that works with these files, which is why I needed this.

## Tests

```sh
python3 -m unittest discover tests
```

`tests/agent-run/` holds the prompt, the script output before and after, and the full diff of two agent runs on the example graph. One reference was broken on purpose before the runs.

Back up your graph or put it in git before you let any agent edit it.

## License

MIT
