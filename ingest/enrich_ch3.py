import json

ENRICH = {
    "3.2.1": ("Noun/Na-Adj + だ", "Declarative state-of-being: 'is X'. Can be omitted in casual speech when context is clear.", "plain, emphatic/masculine-leaning when stated"),
    "3.2.2": ("Noun/Na-Adj + じゃない", "Negative state-of-being: 'is not X'.", "plain/casual (じゃ is casual contraction of では)"),
    "3.2.3": ("Noun/Na-Adj + だった (past) / じゃなかった (negative past)", "Past and negative-past state-of-being: 'was X' / 'was not X'.", "plain"),
    "3.2.4": (None, "Summary recap of the four state-of-being conjugations (non-past/past x positive/negative).", None),
    "3.3.1": (None, "Intro concept: particles attach to words to mark their grammatical function in a sentence.", None),
    "3.3.2": ("Noun + は", "Topic particle: marks what the sentence is about ('as for X'); pronounced /wa/ as a particle.", "neutral"),
    "3.3.3": ("Noun + も", "Inclusive topic particle: 'also'; introduces an additional topic alongside the current one.", "neutral"),
    "3.3.4": ("Noun + が", "Identifier particle: identifies an unspecified subject, answering an implicit question (contrast with は's general topic).", "neutral"),
    "3.4.1": (None, "Intro concept: adjectives directly modify a following noun or attach via particles; split into na-adjectives and i-adjectives.", None),
    "3.4.2": ("Na-Adj + な + Noun (attributive); Na-Adj (+だ/じゃない/だった/じゃなかった) (predicate)", "Na-adjective: conjugates exactly like a noun; needs な only to directly modify a following noun.", "plain"),
    "3.4.3": ("i-Adj (plain); stem+くない (negative); stem+かった (past); stem+くなかった (negative past)", "i-adjective: always ends in い; conjugates without だ; never takes declarative だ.", "plain"),
    "3.4.4": ("いい→よくない／よかった／よくなかった (conjugates from よい)", "Irregular conjugation of いい 'good' (and compounds like かっこいい), which conjugate from the older form よい.", "plain"),
    "3.5.1": (None, "Intro concept: verbs always end a clause; a verb alone (including state-of-being) is a grammatically complete sentence.", None),
    "3.5.2": (None, "Classification rule: verbs ending in る preceded by an i/e vowel sound are usually ru-verbs; all others (and る preceded by a/u/o) are u-verbs. する/来る are irregular exceptions.", None),
    "3.5.3": (None, "Appendix: list of u-verbs that look like ru-verbs (end in いる/える sounds but conjugate as u-verbs) — must be memorized individually.", None),
    "3.6.1": ("ru-verb: drop る + ない; u-verb (う-ending): う→わ+ない; other u-verb: u-vowel→a-vowel+ない; する→しない; くる→こない; ある→ない", "Negative non-past verb form: 'does not X'.", "plain"),
    "3.7.1": ("ru-verb: drop る + た", "Past tense for ru-verbs: 'did X'.", "plain"),
    "3.7.2": ("u-verb euphonic change by ending: す→した, く→いた, ぐ→いだ, む／ぬ／ぶ→んだ, る／つ／う→った; exceptions する→した, くる→きた, 行く→行った", "Past tense for u-verbs.", "plain"),
    "3.7.3": ("Verb negative (〜ない) → 〜なかった", "Past-negative tense, same rule for all verbs: replace the い of ない with かった.", "plain"),
    "3.8.1": ("Noun + を + Verb", "Direct object particle; also marks a place traversed by a motion verb (歩く、走る).", "neutral"),
    "3.8.2": ("Noun + に + Verb", "Target particle: marks the destination/target/time of a verb (motion, existence, change of state). Fixed destination, contrast へ.", "neutral"),
    "3.8.3": ("Noun + へ + motion Verb", "Directional particle: marks the direction one is heading toward; fuzzier than に, only used with directional motion verbs.", "neutral"),
    "3.8.4": ("Noun + で + Verb", "Contextual particle: marks the means/context/location of an action ('by way of').", "neutral"),
    "3.8.5": ("Location + に／へ／で + は／も", "Topic particle attaches to a location particle when the location itself becomes the topic.", "neutral"),
    "3.8.6": ("Noun + は (を dropped)", "Direct object as topic: を cannot combine with は (no をは); the を is simply dropped.", "neutral"),
    "3.9": ("Transitive verb (+を) ⟷ Intransitive verb (+が/は)", "Paired verbs sharing a kanji: transitive = action by a direct agent (落とす 'to drop'), intransitive = occurs without one (落ちる 'to fall').", None),
    "3.9.1": ("Intransitive verb + が／は (never を)", "Must use the particle matching the verb's transitivity; を with an intransitive verb is ungrammatical (except for traversed locations).", None),
    "3.10.1": (None, "Intro concept: conjugated verb/state-of-being clauses act like adjectives and can directly modify a noun.", None),
    "3.10.2": ("Verb/Noun/Adj negative｜past｜past-negative clause + Noun (direct modification; plain non-past だ cannot be used this way)", "State-of-being clauses used as adjectives to modify a noun directly.", None),
    "3.10.3": ("Verb clause (plain form) + Noun", "Relative clause: a verb clause directly modifies a noun, like English 'that/which' clauses.", None),
    "3.10.4": ("[anything in any order] ... Verb (always sentence-final)", "Japanese sentence order is not fixed [Subject][Object][Verb]; only the verb's final position is required, particles mark roles regardless of word order.", None),
    "3.11.1": (None, "Intro concept: と／や／とか group nouns together in different ways; final lesson focused specifically on particles.", None),
    "3.11.2": ("Noun + と + Noun", "Inclusive particle: exhaustive 'and' list, or 'together with' someone/something.", "neutral"),
    "3.11.3": ("Noun + や／とか + Noun", "Vague, non-exhaustive listing: 'and/or, etc.'; とか is the more colloquial variant of や.", "や neutral; とか colloquial"),
    "3.11.4": ("Noun + の + Noun", "Possession/modification ('Bob's book'); also nominalizer that lets verb/adjective clauses stand in for an omitted noun.", "neutral"),
    "3.11.5": ("Clause + の／んだ (んだ is the casual contraction of のだ)", "Explanatory tone: 'the thing is...'; conveys that a reason/explanation is being given rather than plain new information.", "の alone sounds feminine in statements; のだ／んだ neutral/masculine; gender-neutral in questions"),
    "3.12.1": ("i-Adj stem + く; na-Adj + に", "Adjective-to-adverb conversion rule.", None),
    "3.12.2": (None, "Intro concept: sentence-ending particles change the tone/feel of a sentence.", None),
    "3.12.3": ("Sentence + ね", "Seeking agreement: 'right?/isn't it?'", "casual/conversational"),
    "3.12.4": ("Sentence + よ", "Informing the listener of new information: 'you know...'", "casual/conversational"),
    "3.12.5": ("Sentence + よね (order fixed, never ねよ)", "Combines よ (informing) and ね (seeking agreement) in one sentence-ending particle.", "casual/conversational"),
}

path = "out/03-basic-grammar.json"
data = json.load(open(path, encoding="utf-8"))
for s in data:
    sec = s["section"]
    pattern, meaning, formality = ENRICH.get(sec, (None, None, None))
    s["pattern"] = pattern
    s["meaning"] = meaning
    s["formality"] = formality

missing = [s["section"] for s in data if s["section"] not in ENRICH]
print("sections not covered by ENRICH dict:", missing)

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("wrote", path)
