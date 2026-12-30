"""Rebuild research tables without overwriting any archived data or downloading weights."""
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory

STUDIES = ("report", "mitigate", "interface_report", "crossed_report", "cap_report",
           "intent_report", "semantic_report", "reversal_transfer_report", "scope_report",
           "repair_report")


def compare(source, rebuilt):
    files = {p.name for p in rebuilt.glob("*.csv")}
    existing = {p.name for p in source.glob("*.csv")}
    if not files or files != existing:
        raise ValueError(f"CSV inventory mismatch in {source}: {sorted(files ^ existing)}")
    for name in sorted(files):
        if (rebuilt/name).read_bytes() != (source/name).read_bytes():
            raise ValueError(f"Changed table: {source/name}")
    return len(files)


def verify(names=STUDIES):
    total = 0
    for name in names:
        module = import_module("tri." + name)
        with TemporaryDirectory() as tmp:
            module.save(Path(tmp))
            if name == "mitigate":
                import_module("tri.transfer").save(Path(tmp))
            count = compare(module.ROOT, Path(tmp))
        total += count
        print(f"{module.ROOT}: {count} matching tables")
    print(f"Verified {total} tables across {len(names)} studies.")


if __name__ == "__main__":
    verify()
