#!/usr/bin/env python3
"""Check the block references in a Logseq file graph (Markdown). Read-only.

Usage: check_refs.py [GRAPH_FOLDER]     (default: current folder)
Exit:  0 = no errors, 1 = errors found, 2 = wrong usage

Errors:   broken references, duplicate ids, ids that are not a UUID
Warnings: ids Logseq ignores, mixed tab/space bullets, dates Logseq ignores

Needs Python 3.8+, no packages. Follows how Logseq 0.10.9 reads files.
"""
import datetime
import os
import re
import sys

UUID = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
REF = re.compile(r"\(\((" + UUID + r")\)\)")
# Text in (( )) that is nearly a UUID: a typo, or an id somebody cut short.
NEAR_REF = re.compile(r"\(\(([0-9a-zA-Z]+(?:-[0-9a-zA-Z]+){2,})\)\)")
BULLET = re.compile(r"^(\s*)-(?:\s|$)")
HEADING = re.compile(r"^\s*#{1,6}\s")
PROPERTY = re.compile(r"^\s*([^\s:]+)::(?:\s+(.*?))?\s*$")
LIST_ITEM = re.compile(r"^\s*(?:[*+]|\d+\.)\s")
ID_LOOKALIKE = re.compile(r"(?:^|\s)id::?\s*(" + UUID + r")", re.I)
DATE_LINE = re.compile(r"^\s*(SCHEDULED|DEADLINE):\s*(.*)$")
DATE_OK = re.compile(r"^<(\d{4})-(\d{1,2})-(\d{1,2}) ([^\s\d>]+)[^>]*>")
CODE_SPAN = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)")
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
ID_KEYS = {"id", "custom-id", "custom_id"}


def graph_files(root):
    """Yield the Markdown files Logseq loads: no hidden folders, no backups."""
    for folder, dirs, files in os.walk(root):
        rel = os.path.relpath(folder, root).replace(os.sep, "/")
        skip = {"node_modules"}
        if rel.split("/")[-1] == "logseq":
            skip |= {"bak", "version-files"}
        dirs[:] = sorted(d for d in dirs if d not in skip and not d.startswith("."))
        for name in sorted(files):
            if name.lower().endswith((".md", ".markdown")) and not name.startswith("."):
                yield os.path.join(folder, name)


def code_lines(lines):
    """Return (lines in code blocks, lines that open one), as index sets."""
    inside, openers, i = set(), set(), 0
    while i < len(lines):
        body = re.sub(r"^\s*-\s+", "", lines[i]).strip()
        end = None
        if body.startswith(("```", "~~~")):
            end = body[:3]
        elif re.match(r"#\+BEGIN_(SRC|EXAMPLE)", body, re.I):
            end = "#+END_" + body[8:].split()[0]
        if end:
            for j in range(i + 1, len(lines)):  # never closed = not code
                if lines[j].strip().upper().startswith(end.upper()):
                    inside.update(range(i, j + 1))
                    openers.add(i)
                    i = j
                    break
        i += 1
    return inside, openers


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []
        self.ids = {}       # uuid -> (file, line) that owns it
        self.ignored = {}   # uuid -> (file, line, reason)
        self.refs = []      # (uuid, file, line)
        self.files = 0

    def error(self, where, text):
        self.errors.append("%s:%d: error: %s" % (where[0], where[1], text))

    def warn(self, where, text):
        self.warnings.append("%s:%d: warning: %s" % (where[0], where[1], text))


def check_id(report, where, value):
    if not re.fullmatch(UUID, value):
        report.error(where, "id:: is not a UUID, Logseq gives the block a new id: " + value)
        return None
    return value.lower()


def add_block_id(report, found):
    """Register the id of one block. If a block has two, Logseq uses the last."""
    for where, uuid in found[:-1]:
        report.ignored[uuid] = (*where, "the block has a second id:: line")
    for where, uuid in found[-1:]:
        if uuid in report.ids:
            first = report.ids[uuid]
            report.error(where, "duplicate id %s, first used at %s:%d" % (uuid, *first))
        else:
            report.ids[uuid] = where


def check_date(report, where, line):
    kind, rest = DATE_LINE.match(line).groups()
    found = DATE_OK.match(rest)
    if not found or not re.match(r"^\s*\w+:\s", line):
        report.warn(where, "Logseq ignores this %s, write it as <2027-01-09 Sat>" % kind)
        return
    year, month, day, name = found.groups()
    try:
        real = DAYS[datetime.date(int(year), int(month), int(day)).weekday()]
    except ValueError:
        report.warn(where, "%s has a date that does not exist" % kind)
        return
    if name in DAYS and name != real:
        report.warn(where, "%s says %s, but that day is a %s" % (kind, name, real))


def check_file(report, path, name):
    with open(path, encoding="utf-8-sig", errors="replace") as handle:
        lines = handle.read().splitlines()
    code, openers = code_lines(lines)
    report.files += 1
    ids, props, text_seen, list_seen, quote = [], "none", False, False, False
    indents = {}
    for i, line in enumerate(lines):
        where = (name, i + 1)
        bullet = BULLET.match(line)
        if i in code and i not in openers:
            props = "closed" if props == "open" else props
            continue
        if bullet or HEADING.match(line):
            add_block_id(report, ids)
            ids, props, text_seen, list_seen, quote = [], "none", False, False, False
            if bullet and bullet.group(1):
                indents.setdefault("tab" if "\t" in bullet.group(1) else "space", i + 1)
        if i in code:
            continue
        content = line[bullet.end():] if bullet else line
        prop = PROPERTY.match(content)
        if prop:
            if props == "none":
                props = "open"
            key, value = prop.group(1).lower(), prop.group(2) or ""
            if key in ID_KEYS:
                uuid = check_id(report, where, value)
                if uuid and props == "open" and not list_seen:
                    ids.append((where, uuid))
                elif uuid:
                    why = ("it comes right after a list" if list_seen else
                           "it is not next to the block's first properties")
                    report.ignored[uuid] = (*where, why)
        else:
            props = "closed" if props == "open" else props
            # A list right below a quote is part of the quote, so it does not count.
            quote = content.lstrip().startswith(">") or (quote and bool(content.strip()))
            if not content.strip():
                list_seen = False
            elif LIST_ITEM.match(content) and not bullet and not quote:
                list_seen = True
            fake = ID_LOOKALIKE.search(CODE_SPAN.sub("", content))
            if fake:
                report.ignored[fake.group(1).lower()] = (
                    *where, "it must be its own line, written as id:: <uuid>")
            if DATE_LINE.match(line):
                if text_seen:
                    report.warn(where, "Logseq ignores a date below body text, "
                                       "move it under the block's first line")
                else:
                    check_date(report, where, line)
            elif not bullet and content.strip():
                text_seen = not re.match(r"^\s*(:\w+:|CLOCK:)", content)
        visible = CODE_SPAN.sub("", content)
        for ref in REF.finditer(visible):
            report.refs.append((ref.group(1).lower(), where))
        for ref in NEAR_REF.finditer(visible):
            if not re.fullmatch(UUID, ref.group(1)):
                report.error(where, "not a valid block reference: " + ref.group(0))
    add_block_id(report, ids)
    if len(indents) == 2:
        report.warn((name, max(indents.values())),
                    "tab and space bullets in one file, children can land under the wrong parent")


def check_graph(root):
    report = Report()
    for path in graph_files(root):
        check_file(report, path, os.path.relpath(path, root).replace(os.sep, "/"))
    for uuid, where in report.refs:
        if uuid not in report.ids:
            hint = ""
            if uuid in report.ignored:
                hint = " (there is an id at %s:%d, but %s)" % report.ignored[uuid]
            report.error(where, "broken reference ((%s))%s" % (uuid, hint))
    for uuid, (name, line, why) in report.ignored.items():
        if uuid not in report.ids:
            report.warn((name, line), "Logseq ignores this id: " + why)
    return report


def main(argv):
    if len(argv) > 2 or (len(argv) == 2 and argv[1].startswith("-")):
        print(__doc__.strip())
        return 0 if argv[1] in ("-h", "--help") else 2
    root = argv[1] if len(argv) == 2 else "."
    if not os.path.isdir(root):
        print("not a folder: " + root, file=sys.stderr)
        return 2
    report = check_graph(root)
    for line in report.errors + report.warnings:
        print(line)
    print("%d files, %d ids, %d references: %d errors, %d warnings" % (
        report.files, len(report.ids), len(report.refs),
        len(report.errors), len(report.warnings)))
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
