"""Generate blank standalone forms matching the original native review CSVs."""
import json
from pathlib import Path
import sys
from tri.review import forms, prompt, FIELDS


def page(who):
    if who not in ("A", "B"):
        raise ValueError("Use one reader code, A or B")
    items = [[code, *prompt(*key)] for code, key in forms(who).items()]
    data = json.dumps(dict(items=items, fields=FIELDS, reader=who),
                      ensure_ascii=False).replace("<", r"\u003c")
    return Path(__file__).with_name("reader.html").read_text(encoding="utf8").replace("__DATA__", data)


def make(out):
    out.mkdir(parents=True, exist_ok=True)
    for who in "AB":
        (out/f"Reader_{who}.html").write_text(page(who), encoding="utf8")


if __name__ == "__main__":
    make(Path(sys.argv[1]))
