#!/usr/bin/env python3
"""Generate exercises (cloze + mc) into db/content.db from grammar_points/examples already loaded by load.py."""
import json
import random
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "db" / "content.db"

JP_CHAR = r'[぀-ヿ㐀-鿿⺀-⻿⼀-⿟ｦ-ﾟ]'
CANDIDATE_RE = re.compile(JP_CHAR + '+')
BLANK = '＿＿＿'

# Single-char particle candidates substring-match inside unrelated compound words
# (でも "but", では "then/so" are discourse conjunctions, not topic-particle+も/は).
# Reject those occurrences rather than blank the wrong token.
FALSE_COMPOUNDS = {'も': {'でも'}, 'は': {'では'}}

RNG = random.Random(42)
NUM_DISTRACTORS = 3


def extract_candidates(pattern):
    if not pattern:
        return []
    found = set(CANDIDATE_RE.findall(pattern))
    return sorted(found, key=len, reverse=True)


def find_valid(body, cand):
    fake = FALSE_COMPOUNDS.get(cand)
    start = 0
    while True:
        idx = body.find(cand, start)
        if idx == -1:
            return -1
        if not fake or idx == 0 or body[idx - 1] + cand not in fake:
            return idx
        start = idx + 1


def blank_arrow(jp):
    parts = [p.strip() for p in jp.split('→')]
    if len(parts) < 2:
        return None
    answer = parts[-1]
    prompt = ' → '.join(parts[:-1] + [BLANK])
    return prompt, answer


def blank_dialogue(jp, candidates):
    lines = jp.split('\n')
    for i, line in enumerate(lines):
        m = re.match(r'^([^：]{1,12}：)(.+)$', line)
        prefix, body = (m.group(1), m.group(2)) if m else ('', line)
        for cand in candidates:
            idx = find_valid(body, cand)
            if idx != -1:
                new_body = body[:idx] + BLANK + body[idx + len(cand):]
                lines[i] = prefix + new_body
                return '\n'.join(lines), cand
    return None


def blank_sentence(jp, candidates):
    for cand in candidates:
        idx = find_valid(jp, cand)
        if idx != -1:
            prompt = jp[:idx] + BLANK + jp[idx + len(cand):]
            return prompt, cand
    return None


def gen_cloze_for_example(jp, candidates):
    if '→' in jp:
        return blank_arrow(jp)
    if '\n' in jp or '：' in jp:
        return blank_dialogue(jp, candidates)
    return blank_sentence(jp, candidates)


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM exercises")
    cur = conn.cursor()

    rows = cur.execute(
        """SELECT gp.id, gp.chapter_id, gp.pattern, e.jp, e.en
           FROM grammar_points gp JOIN examples e ON e.grammar_point_id = gp.id
           WHERE gp.pattern IS NOT NULL
           ORDER BY gp.chapter_id, gp.sort_order, e.sort_order"""
    ).fetchall()

    cloze_rows = []  # (gp_id, chapter_id, prompt, answer)
    for gp_id, chapter_id, pattern, jp, en in rows:
        candidates = extract_candidates(pattern)
        result = gen_cloze_for_example(jp, candidates)
        if result is None:
            continue
        prompt, answer = result
        cloze_rows.append((gp_id, chapter_id, prompt, answer))

    for gp_id, chapter_id, prompt, answer in cloze_rows:
        cur.execute(
            "INSERT INTO exercises (grammar_point_id, type, prompt, answer, options) VALUES (?, 'cloze', ?, ?, NULL)",
            (gp_id, prompt, answer),
        )

    pool_by_chapter = {}
    for gp_id, chapter_id, prompt, answer in cloze_rows:
        pool_by_chapter.setdefault(chapter_id, []).append(answer)

    mc_count = 0
    for gp_id, chapter_id, prompt, answer in cloze_rows:
        pool = pool_by_chapter[chapter_id]
        same_len = [t for t in pool if t != answer and len(t) == len(answer)]
        others = [t for t in pool if t != answer and len(t) != len(answer)]
        RNG.shuffle(same_len)
        RNG.shuffle(others)
        distractors = []
        for t in same_len + others:
            if len(distractors) >= NUM_DISTRACTORS:
                break
            if t in distractors:
                continue
            distractors.append(t)
        if not distractors:
            continue
        options = distractors + [answer]
        RNG.shuffle(options)
        cur.execute(
            "INSERT INTO exercises (grammar_point_id, type, prompt, answer, options) VALUES (?, 'mc', ?, ?, ?)",
            (gp_id, prompt, answer, json.dumps(options, ensure_ascii=False)),
        )
        mc_count += 1

    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM exercises").fetchone()[0]
    print(f"Generated {len(cloze_rows)} cloze + {mc_count} mc = {total} exercises")
    conn.close()


if __name__ == "__main__":
    main()
