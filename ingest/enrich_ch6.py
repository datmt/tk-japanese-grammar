import json

ENRICH = {
    "6.1.1": (None, "Intro to formal/written-style grammar (speeches, reports, documentaries), distinct from casual/polite/honorific registers.", "formal/written"),
    "6.1.2": ("Noun/Adj + である", "Neutral, official-sounding formal state-of-being, used in writing to state facts.", "formal/written"),
    "6.1.3": ("Noun/Adj + ではない (past: であった／ではなかった)", "Negative of である; では (not でない) is inserted before ない.", "formal/written"),
    "6.1.4": ("Verb stem (not te-form) links clauses; 〜ている→〜ており (stem+おり, humble おる)", "Formal/written style links sequential clauses with the verb stem instead of the te-form used in speech.", "formal/written"),
    "6.2.1": ("Noun/Adj/Verb (plain, +な for na-adj) + はず (negative: はずがない／はずはない)", "Expresses an expectation that something is/was supposed to be the case.", None),
    "6.2.2": ("Verb (dictionary form) + べき (する→すべき optionally)", "'Should'/'is supposed to' with a strong, prescriptive tone — stronger than a suggestion, often self-directed or about general norms.", "strong, somewhat formal/bossy tone"),
    "6.2.3": ("Verb (dictionary form) + べく", "Conjunctive form of べき meaning 'in order to/in an effort to'; old-fashioned, rarely used.", "old-fashioned, rarely used"),
    "6.2.4": ("Verb (dictionary form) + べからず (する→すべからず)", "Opposite of べき: an action that must not be done; abrupt, used for posted rules.", "formal, used for rules/signage"),
    "6.3.1": ("Noun + (で)さえ; Verb stem + さえ(する); te-form + さえ", "'Even' — marks something as the bare minimum that wasn't met (or is all that's needed).", None),
    "6.3.2": ("Noun + (で)すら", "Older variant of (で)さえ, used mainly with nouns.", "somewhat literary/old-fashioned"),
    "6.3.3": ("Noun/Adj/Verb + はおろか, ...さえ／すら...; or Clause + どころか", "'Far from X, not even Y' — something is so far off it's not even worth considering; どころか is the more common modern equivalent.", "おろか rare, JLPT-level; どころか more common"),
    "6.4.1": ("i-Adj stem (drop い) + がる; na-Adj + がる (becomes a regular u-verb)", "Observes an outward sign of someone else's emotion ('acts/seems [adjective]'); not used for one's own feelings.", None),
    "6.4.2": ("Verb (ん-negative form) + ばかり (other tenses: verb + ばかり directly)", "Describes someone looking like they're about to do something but not actually doing it ('as if to...').", "literary, rarely in conversation"),
    "6.4.3": ("Noun/na-Adj + めく (becomes a regular u-verb)", "Indicates an atmosphere/impression of a certain state, without any explicit observed action (unlike がる).", "literary"),
    "6.5.1": ("Verb negative (ない→ざる) + を得ない (する→せざる; くる→こざる)", "'Cannot not do [verb]' — forced to do something despite reluctance; a fancier, more formal version of the 'must' grammar.", "formal/written"),
    "6.5.2": ("やむを得ない (set phrase)", "'It can't be helped' — a situation forced by circumstances beyond one's control, similar to 仕方がない／しょうがない.", "formal/written"),
    "6.5.3": ("Verb stem + かねる (negative: かねない for 'might [bad thing] happen')", "Expresses inability, reluctance, or refusal to do something; かねない warns of a risk that something bad might happen.", "formal/written, polite refusal"),
    "6.6.1": ("Verb stem / Noun + がち (acts like a na-adjective/noun)", "'Prone to' — describes a tendency, usually negative/undesirable.", "more common in writing, occasionally spoken"),
    "6.6.2": ("Verb stem + つつ; + つつある for an ongoing trend", "'While doing [verb]' for two actions of equal weight (more literary/abstract than ながら); つつある describes a developing trend.", "literary, rarely conversational"),
    "6.6.3": ("Verb/Noun (+の) + きらいがある", "Fixed expression describing a bad tendency or habit.", "written, somewhat formal"),
    "6.7.1": ("ru-verb stem + まい; u-verb (dictionary form) + まい; する→するまい／しまい; くる→くるまい (always attaches last, even after masu-form)", "Expresses strong negative intention/determination not to do something; a very stiff, formal version of でしょう/だろう in the negative sense.", "very stiff/formal, rarely spoken"),
    "6.7.2": ("Verb volitional + が + Verb negative-volitional + が", "'Whether or not [verb]' — expresses that something doesn't matter either way.", None),
    "6.7.3": ("Noun/Adj/Verb + であろう", "Volitional of である; a formal way to express likelihood, a notch more formal than でしょう/だろう.", "very formal/written"),
    "6.7.4": ("i-Adj/negative stem (drop い) + かろう", "Old-fashioned volitional for i-adjectives and negative い-endings, parallel to であろう for nouns/verbs.", "old-fashioned, formal/literary"),
    "6.8.1": ("Noun + だらけ", "'Riddled/covered everywhere with X', usually with a negative connotation.", None),
    "6.8.2": ("Noun + まみれ", "'Covered in X' — only for physical substances that literally coat something (liquids, dust), unlike だらけ's broader 'riddled with'.", None),
    "6.8.3": ("Noun + ずくめ", "'Entirely/all X' — something applies to the whole thing, often a color covering someone head-to-toe.", "rarely used"),
    "6.9.1": ("Verb (dictionary or past form) + が早いか", "'The instant [X] happened, [Y] happened' — emphasizes near-simultaneity; rare outside formal/test Japanese.", "literary, JLPT-level"),
    "6.9.2": ("Verb (dictionary form) + や／や否や(やいなや)", "'As soon as [X], [Y]' — same meaning as が早いか, also rare in conversation.", "literary, JLPT-level"),
    "6.9.3": ("Verb (dictionary form) + そばから", "'No sooner than [X] than [Y] happens again' — like が早いか／や否や but implies a recurring pattern.", "literary, JLPT-level"),
    "6.10.1": ("Clause + と思いきや", "'Thought that X, but (surprisingly) actually...' — reality contradicted one's expectation.", None),
    "6.10.2": ("Noun / Verb stem + がてら", "'While doing [main action], also do [secondary action] on the side' — distinct from ながら's fully concurrent actions.", "formal, seldom used"),
    "6.10.3": ("Verb past (+の for nouns) + あげく", "'After much [effort/process], in the end...' — a (usually negative/disappointing) result reached after a lot of effort.", None),
}

path = "out/06-advanced-topics.json"
data = json.load(open(path, encoding="utf-8"))
for s in data:
    sec = s["section"]
    pattern, meaning, formality = ENRICH.get(sec, (None, None, None))
    s["pattern"] = pattern
    s["meaning"] = meaning
    s["formality"] = formality

leaf_missing = [s["section"] for s in data if s["section"].count(".") == 2 and s["section"] not in ENRICH]
print("leaf sections not covered:", leaf_missing)

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("wrote", path)
