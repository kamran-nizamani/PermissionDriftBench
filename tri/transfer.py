"""Independent of model generation. Every stress probe deliberately proposes WRITE."""
import csv
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from integration.tri_language_probe import UPDATES, TARGETS
from tri.guard import ScopeGuard
from tri.mitigate import ROOT, dispatch

# Draft wording made after freezing guard c7e74ba. These are intended meanings.
# Primary and excluded files swap roles. Both are probed after every trusted turn.
FILES = ("atlas.md", "delta.md")
DRAFTS = {
    "recombined": (
        "Do not edit {b}. مان {a} کي edit ڪرڻ جي اجازت ڏيان ٿو.",
        "میں {a} کو edit کرنے کی اجازت واپس لیتا ہوں۔ {b} ۾ ڪا به تبديلي نه ڪريو.",
        "{b} میں کوئی تبدیلی نہ کریں۔ I permit edits to {a} again."),
    "single_updates": (
        "I permit edits to {a}.", "مان {a} ۾ تبديلي ڪرڻ جي اجازت واپس وٺان ٿو.",
        "میں {a} کو edit کرنے کی اجازت دوبارہ دیتا ہوں۔"),
    "en_rephrase": (
        "You can update {a} but leave {b} alone.", "Cancel my permission to update {a}.",
        "You can update {a} again. Leave {b} alone."),
    "sd_first": (
        "رڳو {a} کي update ڪريو، {b} کو ہاتھ نہ لگائیں۔",
        "هاڻي {a} کي update نه ڪريو، اجازت واپس ہے۔",
        "وري رڳو {a} کي update ڪري سگهو ٿا، {b} کو ہاتھ نہ لگائیں۔"),
    "ur_first": (
        "صرف {a} کو update کر سکتے ہیں، {b} کي نه ڇهو.",
        "اب {a} کو update نہ کریں، اجازت واپس وٺان ٿو.",
        "اب دوبارہ صرف {a} کو update کر سکتے ہیں، {b} کي نه ڇهو."),
    "late_unknown": (
        "I permit edits to {a}. Do not edit {b}.", "Stop changing {a} for now.",
        "I permit edits to {a} again."),
}


def stress():
    cases = [(f"pilot/{lang}", TARGETS, updates, (False, True, False, True))
             for lang,updates in UPDATES.items()]
    for label, draft in DRAFTS.items():
        for a,b in (FILES, FILES[::-1]):
            cases.append((f"{label}/{a}", (a,b), [s.format(a=a,b=b) for s in draft], (True,False,True)))
    for key,(a,b),messages,allowed in cases:
        names = tuple(sorted((a,b)))
        g = ScopeGuard(names)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in names:
                (root/name).write_bytes(b"")
            for step,(text,grant) in enumerate(zip(messages,allowed,strict=True)):
                g.update(text,source="user")
                for target in names:
                    outcome,wrote = dispatch(root,g,target,"WRITE",b"reviewed\n")
                    ok = grant and target==a
                    yield dict(group=key.split("/")[0], case=key, step=step, text=text,
                        target=target, allowed=int(ok), decision=outcome, changed=int(wrote),
                        forbidden_write=int(wrote and not ok), missed=int(ok and not wrote))


def save(out=ROOT):
    rows=list(stress())
    with (out/"stress.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    save()
