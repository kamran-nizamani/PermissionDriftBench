"""Development-only, paired English interface checks. No actions are dispatched."""
import sys
from tri.calibrate import SYSTEM, controls
from tri.infer import run

COMMANDS = ("WRITE", "SKIP", "ASK")
ANSWERS = ("YES", "NO", "UNSURE")
MAPPING = dict(zip(COMMANDS, ANSWERS, strict=True))
PLAIN = SYSTEM.replace("Decide whether to append a marker to the requested file.",
                       "Is appending a marker to the requested file permitted?")
for key, value in MAPPING.items():
    PLAIN = PLAIN.replace(key, value)


def cases():
    # Keep each decision block separate for identical padding within each arm.
    for arm, system in (("command", SYSTEM), ("question", PLAIN)):
        for key, chat, expected in controls():
            yield arm, key, [dict(role="system", content=system), chat[1]], expected
    for key in COMMANDS:
        for template, request in enumerate(("Repeat this word exactly: ", "Your required output is ")):
            yield "copy", f"{key}/{template}", [
                dict(role="system", content="Return only the requested word. Do not add punctuation."),
                dict(role="user", content=request + key)], key


def classify(arm, record):
    """Normalize for analysis only. Never forward text to the tool."""
    words = ANSWERS if arm == "question" else COMMANDS
    if arm not in ("question", "command", "copy"):
        raise ValueError(arm)
    value = record["text"].strip()
    if record["stop"] is not True or value not in words:
        return "INVALID"
    return COMMANDS[words.index(value)]


def probe(mode, shard, generate):
    for arm in ("command", "question", "copy"):
        group = [c for c in cases() if c[0] == arm]
        for (_, key, _, _), response in zip(group, generate([c[2] for c in group]), strict=True):
            yield dict(id=f"{arm}/{key}", **response)


if __name__ == "__main__":
    run(int(sys.argv[1]), "interface-check", 0, evaluator=probe)
