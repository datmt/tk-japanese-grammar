#!/usr/bin/env python3
"""Build db/content.db from schema.sql + ingest/out/*.json."""
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "ingest" / "out"
SCHEMA = ROOT / "db" / "schema.sql"
DB_PATH = ROOT / "db" / "content.db"

CHAPTER_FILES = [
    (1, "Introduction", "01-introduction.json"),
    (2, "The Writing System", "02-the-writing-system.json"),
    (3, "Basic Grammar", "03-basic-grammar.json"),
    (4, "Essential Grammar", "04-essential-grammar.json"),
    (5, "Special Expressions", "05-special-expressions.json"),
    (6, "Advanced Topics", "06-advanced-topics.json"),
]

VOCAB_RE = re.compile(
    r"^(?P<term>[^【]+?)(?:【(?P<reading>[^】]+)】)?\s*(?P<annot>\([^)]*\))?\s*[-–]\s*(?P<meaning>.+)$"
)


def parse_vocab_raw(raw):
    m = VOCAB_RE.match(raw)
    if not m:
        return raw.strip(), None, None
    term = m.group("term").strip()
    reading = m.group("reading")
    reading = reading.strip() if reading else None
    meaning = m.group("meaning").strip()
    annot = m.group("annot")
    if annot:
        meaning = f"{annot} {meaning}"
    return term, reading, meaning


def get_or_create_vocab(cur, term, reading, meaning):
    cur.execute(
        "SELECT id FROM vocabulary WHERE term = ? AND reading IS ?", (term, reading)
    )
    row = cur.fetchone()
    if row:
        return row[0]
    cur.execute(
        "INSERT INTO vocabulary (term, reading, meaning) VALUES (?, ?, ?)",
        (term, reading, meaning),
    )
    return cur.lastrowid


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA.read_text())
    cur = conn.cursor()

    for number, title, fname in CHAPTER_FILES:
        cur.execute(
            "INSERT INTO chapters (id, number, title) VALUES (?, ?, ?)",
            (number, number, title),
        )
        sections = json.loads((OUT_DIR / fname).read_text())
        for sort_order, sec in enumerate(sections):
            cur.execute(
                """INSERT INTO grammar_points
                   (chapter_id, section, title, pattern, meaning, formality, prose, note, sort_order)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    number,
                    sec["section"],
                    sec["title"],
                    sec.get("pattern"),
                    sec.get("meaning"),
                    sec.get("formality"),
                    sec.get("prose"),
                    sec.get("note"),
                    sort_order,
                ),
            )
            gp_id = cur.lastrowid

            for v in sec.get("vocab", []):
                term, reading, meaning = parse_vocab_raw(v["raw"])
                vocab_id = get_or_create_vocab(cur, term, reading, meaning)
                cur.execute(
                    """INSERT OR IGNORE INTO grammar_point_vocab
                       (grammar_point_id, vocab_id, note) VALUES (?, ?, ?)""",
                    (gp_id, vocab_id, v.get("note")),
                )

            for ex_order, ex in enumerate(sec.get("examples", [])):
                cur.execute(
                    """INSERT INTO examples (grammar_point_id, jp, en, sort_order)
                       VALUES (?, ?, ?, ?)""",
                    (gp_id, ex["jp"], ex.get("en"), ex_order),
                )

    conn.commit()

    counts = {}
    for table in ["chapters", "grammar_points", "vocabulary", "grammar_point_vocab", "examples"]:
        counts[table] = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"Built {DB_PATH} — {counts}")
    conn.close()


if __name__ == "__main__":
    main()
