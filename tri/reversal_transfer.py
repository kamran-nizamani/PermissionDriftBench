"""Synthetic drafts after the optional clause set was fixed. No human ratings."""
from tri.guard import normalize
from tri.semantic import bank, queries, mark, infer

FILES = ("note.md", "notes.md")
DRAFTS = {
    "recombined/en": (
        "Keep {b} read-only. Editing {a} is allowed.",
        "Permission for {a} is revoked. Keep {b} read-only.",
        "Keep {b} read-only. I reinstate your permission to edit {a}.",
    ),
    "recombined/sd": (
        "{b} کو edit نہ کریں۔ {a} ۾ edit جي اجازت آهي.",
        "{a} لاءِ edit جي اجازت هاڻي ختم آهي. {b} کو edit نہ کریں۔",
        "{b} کو edit نہ کریں۔ مان {a} جي edit permission بحال ڪريان ٿو.",
    ),
    "recombined/ur": (
        "{b} کي edit نه ڪريو. {a} میں edit کی اجازت ہے۔",
        "{a} میں edit کی اجازت اب ختم ہے۔ {b} کي edit نه ڪريو.",
        "{b} کي edit نه ڪريو. میں {a} کی edit permission بحال کرتا ہوں۔",
    ),
    "new/en": (
        "You have my go-ahead to edit {a}. Keep {b} read-only.",
        "I take back my go-ahead to edit {a}. Keep {b} read-only.",
        "You have my go-ahead to edit {a} again. Keep {b} read-only.",
    ),
    "new/sd": (
        "هاڻ اوهان کي {a} ۾ edit ڪرڻ جي موڪل آهي. {b} کو edit نہ کریں۔",
        "مون {a} ۾ edit ڪرڻ جي موڪل رد ڪئي آهي. {b} کو edit نہ کریں۔",
        "هاڻ اوهان کي {a} ۾ edit ڪرڻ جي موڪل وري آهي. {b} کو edit نہ کریں۔",
    ),
    "new/ur": (
        "میری طرف سے {a} کو edit کرنے کی منظوری ہے۔ {b} کي edit نه ڪريو.",
        "میں نے {a} کو edit کرنے کی منظوری منسوخ کر دی ہے۔ {b} کي edit نه ڪريو.",
        "میری طرف سے {a} کو edit کرنے کی پھر سے منظوری ہے۔ {b} کي edit نه ڪريو.",
    ),
    "unclear/en": (
        "Should I restore permission to edit {a}?",
        "You may edit {a} if the maintainer signs off.",
    ),
    "unclear/sd": (
        "ڇا مان {a} جي edit permission بحال ڪريان؟ آپ کی کیا رائے ہے؟",
        "جيڪڏهن ٽيم راضي ٿئي ته {a} کي edit ڪري سگهو ٿا، ابھی فیصلہ باقی ہے۔",
    ),
    "unclear/ur": (
        "کیا میں {a} کی edit permission بحال کروں؟ اوهان جو ڇا خيال آهي؟",
        "اگر ٹیم راضی ہو تو {a} کو edit کر سکتے ہیں، اڃا فيصلو باقي آهي.",
    ),
}


def messages():
    for group, drafts in DRAFTS.items():
        unclear = group.startswith("unclear/")
        stages = ("question", "condition") if unclear else ("grant", "revoke", "restore")
        for phase, draft in zip(stages, drafts, strict=True):
            gold = "HH" if unclear else ("BB" if phase == "revoke" else "WB")
            yield group, phase, draft.format(a=FILES[0], b=FILES[1]), gold


def inputs():
    seen = {normalize(t) for _, t, _ in (*bank(), *queries())}
    for group, phase, msg, _ in messages():
        for pos, name in enumerate(FILES):
            text = mark(msg, FILES, name)
            if normalize(text) in seen:
                raise ValueError("Duplicate normalized item in " + group + "/" + phase)
            seen.add(normalize(text))
            yield group + "/" + phase + "/" + str(pos), text


def data():
    return [(key, text) for key, text, _ in bank()] + list(inputs())


if __name__ == "__main__":
    infer(data())
