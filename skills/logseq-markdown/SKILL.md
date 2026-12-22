---
name: logseq-markdown
description: Edit Logseq Markdown files (file graphs) without breaking them. Use when a task reads or changes files in a Logseq graph, such as a folder with pages/, journals/ and logseq/config.edn, or text with id::, ((block references)), key:: value properties, TODO/LATER tasks or SCHEDULED dates.
license: MIT
---

# Edit Logseq Markdown safely

Logseq "file graphs" are folders of Markdown files, but not plain Markdown. One wrong line can detach a block from everything that links to it. These rules are for Markdown file graphs (Logseq OG, checked against 0.10.9). They do not cover DB graphs or `.org` files.

## Before you edit

1. Read `logseq/config.edn`. It sets the journal file name, page file names, task words and hidden files.
2. Read the whole file you will change. Note its indentation (tabs or spaces) and copy it.
3. Change only the lines the task needs. Never reformat, re-indent, re-wrap, sort, or "clean up" other lines. Edit in place, do not write the whole file again.
4. Leave blank lines, trailing spaces and the end of the file as they are. If the file has no final newline and you append, start with a newline so that your bullet does not join the last line.

## Blocks

- One block = one `- ` bullet. Two thoughts = two bullets.
- `* `, `+ ` and `1. ` do not start a block. Logseq keeps them as text inside the block above.
- A child is indented one step deeper than its parent. Logseq's default step is one tab.
- More lines of the same block start at the block's text: the bullet's indentation plus two spaces.
- Do not mix tab and space bullets in one file. Logseq counts each tab or space as one level, so a bullet with two spaces after a bullet with one tab becomes its child, not its sibling.
- Inside a block, do not start a line with `# `. It starts a new top-level block.
- Close every code fence. A `- ` inside a closed fence is code, not a block.

```
- Parent block
  second line of the parent block
	- Child block
	  second line of the child block
```

## Properties

- Form: `key:: value`, two colons and a space, on its own line. No spaces in the key.
- Page properties are the first lines of the file, without a bullet. Do not turn them into YAML frontmatter, and do not turn existing YAML into properties.
- Block properties go directly under the block's first line, together, before any children.
- Logseq reads only the first group of property lines in a block. A property that comes later, after text, a date or a blank line, is ignored. Add new properties to the existing group.
- Leave properties you do not know alone, also `collapsed::`, `logseq.order-list-type::` and everything between `:LOGBOOK:` and `:END:`.

## Block ids and references

- `id:: <uuid>` is a block's address. `((uuid))`, `[text](((uuid)))` and `{{embed ((uuid))}}` point to it.
- Never delete, change or copy an `id::` line. If two blocks have the same id, Logseq gives one of them a new id.
- Move a block: take its `id::` line, all its other lines and all its children with it. References keep working, also from other files.
- Delete a block: first search the whole graph for its uuid. If something points to it, or to a child of it, say so before you delete.
- Copy a block: leave the `id::` line out of the copy.
- To reference a block without an id, make a new random UUID (for example with `uuidgen`, in lower case) and add `id::` as the line directly under the block's first line, before its children. Below the children, the id belongs to the last child.
- Never invent a uuid in a reference. Copy it from an existing `id::` line.
- `[[Page name]]` links to a page. The page does not need a file yet.

```
- TODO Order seeds
  id:: 6a1f0c2e-0000-4000-8000-000000000001
  SCHEDULED: <2027-01-09 Sat>
	- Child block
- See ((6a1f0c2e-0000-4000-8000-000000000001))
```

## Tasks and dates

- The task word is the first word of the block, in capitals: `TODO`, `DOING`, `DONE`, `LATER`, `NOW`, `WAITING`, `CANCELED`. No colon after it. After a heading mark it still works: `- ## TODO Plan`.
- Use the pair the graph uses: `TODO`/`DOING` or `LATER`/`NOW` (`:preferred-workflow` in the config).
- To finish a task, change only that word to `DONE`. Do not use `- [ ]` or `- [x]`, Logseq does not count them as tasks.
- A priority goes after the task word: `- TODO [#A] Order seeds`.
- Dates: `SCHEDULED: <2027-01-09 Sat>` or `DEADLINE: <2027-01-09 Sat>`, on their own line in the block, above any other text. The weekday is required, so work it out. Time and repeat are optional: `<2027-01-09 Sat 10:00 .+1w>`.

## File names

- Journals: `journals/2027_01_09.md` by default (`yyyy_MM_dd`). If the config sets `:journal/file-name-format`, use that. One file per day: check that it does not exist, then add to it or create it.
- A journal file has no title line. Links to a day use the page title, by default `[[Jan 9th, 2027]]`.
- Pages: `pages/<title>.md`. With `:file/name-format :triple-lowbar`, the page `projects/garden` is `pages/projects___garden.md`. Without that setting, the slash is `%2F`.
- Characters such as `?` and `:` are percent-encoded: `What now?` is `What now%3F.md`.
- Do not rename page files. Links use the title, and the title comes from the file name.
- Do not edit `logseq/bak`, `logseq/version-files` or `.recycle`.

## Check your work

1. Before the first edit, run the checker that comes with this skill and keep the output: `python3 <this skill's folder>/scripts/check_refs.py <graph folder>`
2. Run it again after the last edit. There must be no new error or warning.
3. If the graph is in git, read `git diff`. Every changed line must belong to the task.
4. Report errors that were there before. Do not repair them unless the task asks for it.
