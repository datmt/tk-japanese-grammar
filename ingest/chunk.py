import re
import sys
import json
from pathlib import Path

SECTION_RE = re.compile(r'^(\d+\.\d+(?:\.\d+)?)\s+(.+)$')
PAGE_NUM_RE = re.compile(r'^\s*\d+\s*$')
HEADER_FOOTER_RE = re.compile(r'^\s*(CHAPTER \d+\.|^\d+\.\d+\.?\s+[A-Z\s\-]+$)')
EXAMPLE_HEADER_RE = re.compile(r'^Example\s+\d+$')
JP_DIALOGUE_RE = re.compile(r'^[^\s：]{1,12}：.+')
EN_DIALOGUE_RE = re.compile(r"^[A-Za-z][A-Za-z\-.' ]{0,20}:\s+.+")


def strip_page_noise(lines):
    out = []
    for ln in lines:
        if PAGE_NUM_RE.match(ln):
            continue
        # repeated running header/footer lines like "3.2. EXPRESSING STATE-OF-BEING   CHAPTER 3. BASIC GRAMMAR"
        if 'CHAPTER' in ln and re.search(r'\d+\.\d+\.\s+[A-Z]', ln):
            continue
        if re.match(r'^CHAPTER \d+\.\s+[A-Z\s\-]+\s+\d+\.\d+\.', ln):
            continue
        out.append(ln)
    return out


def split_sections(text):
    lines = text.split('\n')
    lines = strip_page_noise(lines)

    sections = []
    cur_title = None
    cur_num = None
    cur_lines = []

    for ln in lines:
        m = SECTION_RE.match(ln.strip())
        if m and len(m.group(1).split('.')) >= 2:
            if cur_title is not None:
                sections.append((cur_num, cur_title, cur_lines))
            cur_num, cur_title = m.group(1), m.group(2).strip()
            cur_lines = []
        else:
            cur_lines.append(ln)
    if cur_title is not None:
        sections.append((cur_num, cur_title, cur_lines))
    return sections


def parse_vocab(block_lines):
    vocab = []
    i = 0
    while i < len(block_lines):
        ln = block_lines[i].strip()
        m = re.match(r'^\d+\.\s+(.+)', ln)
        if m:
            entry = m.group(1)
            note = None
            if i + 1 < len(block_lines) and block_lines[i + 1].strip().startswith('＊'):
                note = block_lines[i + 1].strip().lstrip('＊').strip()
                i += 1
            vocab.append({'raw': entry, 'note': note})
        i += 1
    return vocab


def parse_examples(block_lines):
    examples = []
    i = 0
    jp = None
    while i < len(block_lines):
        ln = block_lines[i].strip()
        m = re.match(r'^\d+\.\s+(.+)', ln)
        if m:
            jp = m.group(1)
            en = None
            j = i + 1
            while j < len(block_lines) and not block_lines[j].strip():
                j += 1
            if j < len(block_lines) and not re.match(r'^\d+\.\s', block_lines[j].strip()):
                en = block_lines[j].strip()
                i = j
            examples.append({'jp': jp, 'en': en})
        i += 1
    return examples


def extract_dialogue_examples(lines):
    """Pull 'Example N' header + dialogue-turn blocks (speaker：jp / Speaker: en pairs)
    out of remaining prose lines. Returns (examples, remaining_lines)."""
    examples = []
    out = []
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i].strip()
        if EXAMPLE_HEADER_RE.match(ln):
            i += 1
            while i < n and not lines[i].strip():
                i += 1
            turns = []
            while i + 1 < n:
                jp_ln = lines[i].strip()
                en_ln = lines[i + 1].strip()
                if JP_DIALOGUE_RE.match(jp_ln) and EN_DIALOGUE_RE.match(en_ln):
                    turns.append((jp_ln, en_ln))
                    i += 2
                    while i < n and not lines[i].strip():
                        i += 1
                else:
                    break
            if turns:
                examples.append({
                    'jp': '\n'.join(t[0] for t in turns),
                    'en': '\n'.join(t[1] for t in turns),
                })
        else:
            out.append(lines[i])
            i += 1
    return examples, out


def extract_named_block(lines, name):
    """Pull lines after a 'Name' marker line until next blank-blank gap or another known marker."""
    start = None
    for idx, ln in enumerate(lines):
        if ln.strip() == name:
            start = idx + 1
            break
    if start is None:
        return None, lines
    end = start
    blanks = 0
    markers = {'Vocabulary', 'Examples', 'Note'}
    while end < len(lines):
        s = lines[end].strip()
        if s in markers and end != start:
            break
        if s == '':
            blanks += 1
            if blanks >= 2:
                break
        else:
            blanks = 0
        end += 1
    block = lines[start:end]
    remaining = lines[:start - 1] + lines[end:]
    return block, remaining


def parse_section(num, title, lines):
    vocab_block, rest = extract_named_block(lines, 'Vocabulary')
    examples_block, rest = extract_named_block(rest, 'Examples')
    note_block, rest = extract_named_block(rest, 'Note')

    vocab = parse_vocab(vocab_block) if vocab_block else []
    examples = parse_examples(examples_block) if examples_block else []
    note_text = '\n'.join(l for l in note_block if l.strip()).strip() if note_block else None

    dialogue_examples, rest = extract_dialogue_examples(rest)
    examples = examples + dialogue_examples

    prose = '\n'.join(rest).strip()
    prose = re.sub(r'\n{3,}', '\n\n', prose)

    return {
        'section': num,
        'title': title,
        'vocab': vocab,
        'examples': examples,
        'note': note_text,
        'prose': prose,
    }


def main():
    path = Path(sys.argv[1])
    text = path.read_text(encoding='utf-8')
    sections = split_sections(text)
    parsed = [parse_section(n, t, l) for n, t, l in sections]
    print(json.dumps(parsed, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
