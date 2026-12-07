#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl", "pyyaml"]
# ///
"""Export the Books/ notes to an xlsx file for the read-only Drive copy.

Usage:
    uv run export_books.py --vault <path to Obsidian vault> [--out ~/Downloads/Books.xlsx]

Reads every note in Books/ with `type: book`, writes one row per book with all
properties and the "## Comments" section. The file is written outside the vault
so obsidian-git does not commit it. Upload it to Drive by hand, keeping the same
filename so the shared link stays the same.
"""
import argparse
import datetime
import re
from pathlib import Path

import yaml
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

# (header, property, column width)
COLUMNS = [
    ("Title", "title", 50),
    ("Authors", "authors", 30),
    ("Status", "status", 12),
    ("Bought", "bought", 9),
    ("India Published", "india_published", 9),
    ("Reference Count", "reference_count", 9),
    ("Reference Sources", "reference_sources", 16),
    ("Language", "language", 11),
    ("Kid Friendly", "kid_friendly", 9),
    ("Drop From Shelf", "drop_from_shelf", 9),
    ("Category", "category", 20),
    ("Rating", "rating", 8),
    ("Blog URL", "blog_url", 30),
    ("Blog Note", "blog_note", 25),
    ("Added", "added", 12),
    ("Read Date", "read_date", 12),
    ("Updated", "updated", 12),
]


def plain(value):
    """Turn a property value into spreadsheet text: links lose [[ ]], lists are joined."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "YES" if value else "NO"
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    if isinstance(value, list):
        return ", ".join(plain(v) for v in value)
    if isinstance(value, (int, float)):
        return value
    return re.sub(r"\[\[([^\]|]+)(\|[^\]]*)?\]\]", r"\1", str(value))


def read_note(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        return None, ""
    props = yaml.safe_load(m.group(1)) or {}
    body = m.group(2)
    c = re.search(r"^## Comments\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    comments = "\n".join(
        line[2:].strip() for line in (c.group(1).splitlines() if c else []) if line.startswith("- ") and line[2:].strip()
    )
    return props, comments


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=".", help="Obsidian vault root (default: current folder)")
    ap.add_argument("--out", default=str(Path.home() / "Downloads" / "Books.xlsx"))
    args = ap.parse_args()
    vault = Path(args.vault).expanduser().resolve()
    if not (vault / "Books").is_dir():
        raise SystemExit(f"No Books/ folder in {vault} - pass --vault")

    rows = []
    for path in sorted((vault / "Books").glob("*.md")):
        props, comments = read_note(path)
        if not props or props.get("type") != "book":
            continue
        props.setdefault("title", path.stem)
        rows.append([plain(props.get(p)) for _, p, _ in COLUMNS] + [comments])
    rows.sort(key=lambda r: str(r[0]).lower())

    wb = Workbook()
    ws = wb.active
    ws.title = "Books"
    ws.append([h for h, _, _ in COLUMNS] + ["Comments"])
    for r in rows:
        ws.append(r)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for i, (_, _, width) in enumerate(COLUMNS + [("", "", 60)], start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    for cell in ws[get_column_letter(len(COLUMNS) + 1)][1:]:
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions

    out = Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"Exported {len(rows)} books to {out}")


if __name__ == "__main__":
    main()
