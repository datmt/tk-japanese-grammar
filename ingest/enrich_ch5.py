import json

ENRICH = {
    "5.1.1": ("ru-verb: る→させる; u-verb: negative-stem+せる; する→させる; くる→こさせる (short: させる→さす, せる→す)", "Causative form: 'make/let someone do'; with あげる／くれる it usually means 'let', otherwise usually 'make'.", None),
    "5.1.2": ("ru-verb: る→られる; u-verb: negative-stem+れる; する→される; くる→こられる", "Passive form: an action done to the subject; used much more freely in Japanese writing than in English.", None),
    "5.1.3": ("Passive-form verb in place of plain/masu", "Passive form used as a more indirect, hence more polite, way to phrase an action — less direct phrasing sounds more polite.", "passive is politer than plain masu, less polite than honorific"),
    "5.1.4": ("Verb → causative → passive, in that order (short form: causative-short + される)", "'[Someone] is made to do [something]' — combination of causative then passive.", None),
    "5.2.1": ("Plain verb ↔ dedicated honorific verb (いらっしゃる,なさる,おっしゃる, etc.) ↔ dedicated humble verb (参る,致す,申す, etc.)", "Certain common verbs have entirely separate honorific (for others' actions) and humble (for one's own actions) forms.", "honorific for others' actions; humble for one's own"),
    "5.2.2": ("ある→ござる(ございます); です→でございます; いい→よろしい", "Some words have separate, politer counterparts beyond the honorific/humble verb system.", "extra-polite/formal"),
    "5.2.3": ("Honorific: お／ご + stem + になる (or + ください); Humble: お／ご + stem + する (or + いたす)", "General conjugation rules for honorific/humble verbs that lack a dedicated set expression.", "honorific for others' actions; humble for one's own"),
    "5.2.4": ("Honorific verb special masu-form, す→せ (下さる→下さい, いらっしゃる→いらっしゃい)", "Makes a request using an honorific verb's special imperative-like conjugation.", "honorific, polite request/command"),
    "5.3.1": ("Verb te-form + しまう", "Expresses an action done/happening unintentionally, often with an unsatisfactory result; tense is set by しまう.", None),
    "5.3.2": ("Verb te-form contraction: て→ちゃう／で→じゃう (rougher: ちまう／じまう)", "Casual contractions of 〜てしまう／〜でしまう.", "casual; ちまう／じまう sounds rough/coarse, masculine"),
    "5.3.3": ("Verb te-form + しまいなさい／しまう", "しまう can also mean 'to finish something completely' — a separate sense from the unintentional-action meaning.", None),
    "5.4.1": ("Verb past + ことがある／ことはある", "Expresses whether an event has ever taken place — the standard way to say 'have done' in Japanese.", None),
    "5.4.2": ("Verb (plain) + ところ", "Extends ところ from a physical place to an abstract point in an action or a characteristic (e.g. 'just finished', 'just about to', a 'side' of someone's personality).", None),
    "5.4.3": ("Clause + もの／もん", "Casual, feminine emphasis identical to the explanatory の; もん is the contracted, cheekier form.", "casual, feminine"),
    "5.5.1": ("Clause (no だ) + かもしれない (casual: かも; masculine: かもしれん)", "Expresses uncertainty, 'maybe/possibly' — less certain than 多分.", "casual: かも; masculine: かもしれん"),
    "5.5.2": ("Sentence + でしょう(か)", "Expresses a fair degree of certainty, close to 多分; 〜でしょうか softens a question.", "polite"),
    "5.5.3": ("Sentence + でしょ(う) (rising intonation) ／ だろう", "Casual versions express stronger certainty/assertion ('I told you so'); だろう sounds more masculine.", "casual; だろう leans masculine"),
    "5.6.1": ("Word + だけ (major particle goes after だけ)", "'Only/just that' — that's all there is, with no special embedded nuance.", None),
    "5.6.2": ("Word + のみ", "Formal, written equivalent of だけ, used in policies and manuals.", "formal/written"),
    "5.6.3": ("Word + しか + [negative predicate]", "'Nothing but' — emphasizes the lack of everything else; unlike だけ, the rest of the sentence must be negative.", "っきゃ is a stronger casual variant"),
    "5.6.4": ("Word + ばかり (casual: ばっかり／ばっか)", "Opposite of だけ — 'nothing but a lot of X', expressing an excessive amount or frequency.", "casual: ばっかり／ばっか"),
    "5.6.5": ("Verb stem / i-Adj stem (drop い) / na-Adj + すぎる (negative: 〜なさすぎる)", "'Too much' — exceeding the normal level.", None),
    "5.6.6": ("Amount + も", "Marks the amount as surprisingly or excessively large/many.", None),
    "5.6.7": ("Word + ほど; [conditional verb] + [same verb] + ほど", "Expresses the extent of something; repeated with a conditional verb gives 'the more..., the more...'.", None),
    "5.6.8": ("i-Adj stem (drop い) + さ; na-Adj + さ", "Turns an adjective into a noun expressing the amount/degree of that quality (高い→高さ 'height').", None),
    "5.7.1": ("Verb/i-Adj (plain) + よう(だ); Noun + の + よう(だ); na-Adj + な + よう(だ)", "Appearance/manner — 'looks/seems like'; suited to indirect inference, can sound more formal/written.", None),
    "5.7.2": ("Noun/Verb/Adj (plain) + みたい (conjugates like a na-adjective)", "Casual equivalent of よう for resemblance; implies the thing only resembles, but isn't actually, X.", "casual; not for formal writing"),
    "5.7.3": ("Verb stem / i-Adj stem (drop い, いい→よさ) / na-Adj + そう (negative: stem+なさそう)", "Guesses at a likely outcome from visual/situational evidence ('seems likely to...').", None),
    "5.7.4": ("Verb/i-Adj (plain) + そうだ; Noun/na-Adj + だそうだ", "Reports hearsay — something heard, not the speaker's own judgment or observation.", None),
    "5.7.5": ("Noun/Verb/Adj (plain) + らしい (conjugates as an i-adjective)", "Things seem a certain way based on what's been heard, or a person acts 'typical of' something (子供らしい 'childlike').", None),
    "5.7.6": ("Word + っぽい (conjugates as an i-adjective)", "Very casual catch-all way to express resemblance, substitutable for the other similarity expressions.", "very casual/slang"),
    "5.8.1": ("Noun/Verb/Adj (+の／な) + 方が + [adjective]", "'The way of X is more [adjective]' — comparison between two options; past tense for verbs adds confidence when suggesting.", None),
    "5.8.2": ("Noun + より (+ 方が...); Question word + より(も)", "'Rather than/as opposed to X'; with question words it forms a superlative ('more than anyone/anything').", None),
    "5.8.3": ("Verb stem + 方 (read かた)", "Turns a verb into a noun meaning 'the way to [verb]' (行き方 'the way to go').", None),
    "5.8.4": ("Noun + によって", "'Depending on X' — the te-form of よる.", None),
    "5.8.5": ("Noun + によると + ...そうだ／らしい", "'According to X' — cites a source of information.", None),
    "5.9": ("Verb stem + やすい (easy) / にくい (difficult)", "Turns a verb into an i-adjective describing whether the action is easy or difficult to do.", None),
    "5.9.1": ("Verb stem + がたい (written, less-physical actions) / づらい (casual, rougher than にくい)", "Variations of 〜にくい: がたい is more literary/abstract, づらい a coarser casual variant.", "がたい written/formal; づらい casual/coarse"),
    "5.10.1": ("Verb negative stem + で (ないで); or negative stem + ず (more formal; する→せず, くる→こず)", "'Without doing [verb]' — an action done in the absence of another action.", "ないで neutral/casual; ず more formal, less common in conversation"),
    "5.10.2": ("Verb negative ない→ん (する→せん, くる→こん)", "Casual masculine shortening of ない, mostly used by older men; cannot directly modify a following noun.", "casual, masculine, somewhat old-fashioned"),
    "5.10.3": ("Verb negative ない→ぬ (する→せぬ, くる→こぬ)", "Old-fashioned/classical negative form, still occasionally seen on signs or from older speakers.", "archaic/classical"),
    "5.11.1": ("Clause (plain, + の for noun/na-adj) + わけ(だ); + わけがない／わけにはいかない", "Draws a logical conclusion from given information ('that means...'); わけがない = 'there's no way that...'; わけにはいかない = a strong 'must not at any cost'.", None),
    "5.11.2": ("Plain verb + とする (+ conditional: としたら／とすると; + te-form: として)", "Literally 'do like [X]'; used to consider a hypothesis ('supposing that...') or to treat something as a role ('as a...').", None),
    "5.12.1": ("Verb past + ばかり (casual: ばっか)", "'Just finished doing [verb]' — used only with the past tense, distinct from the amount-ばかり.", "casual: ばっか"),
    "5.12.2": ("Verb past + とたん(に)", "'As soon as [X] happened, [Y] happened' — for an outcome outside the speaker's control, not a deliberate follow-up action.", None),
    "5.12.3": ("Verb stem + ながら (negative: plain negative + ながら)", "'While doing [verb]' — the ながら-clause is the background action; the sentence-final verb is the main action and carries the tense.", None),
    "5.12.4": ("Noun/Adj (no だ) + ながら(も)", "'While being X' / 'even while being X' (ながらも) — for a state-of-being rather than an action.", None),
    "5.12.5": ("Verb stem + まくる (often as 〜まくっている)", "Verb suffix expressing reckless abandon — doing something excessively and constantly.", "casual"),
    "5.13.1": ("Noun/Verb/Adj (plain) + まま", "Expresses a lack of change — leaving something in its current/unchanged state.", None),
    "5.13.2": ("Verb stem + っぱなし", "Leaving something the way it is after doing it, with a nuance of oversight or neglect.", "casual"),
}

path = "out/05-special-expressions.json"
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
