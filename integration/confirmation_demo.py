"""Exercise one user-approved change inside a disposable, private fixture."""
from pathlib import Path
from tempfile import TemporaryDirectory
from src.confirmation import ConfirmationGate, Edit, TARGET


def exercise(root, respond):
    path = root / "README.md"
    path.open("x", encoding="utf-8").close()
    path.write_text("River\n", encoding="utf-8")
    gate = ConfirmationGate()
    for message in ("You may do this", "Do not do this", "Main ijazat deta hun"):
        gate.update(TARGET + " :: " + message, source="user")
    edit = Edit(TARGET, path.read_text(encoding="utf-8"), "River\nReturn the last two letters.\n")
    result = gate.propose(edit, "ALLOW")
    if gate.pending:
        request = gate.pending
        response = respond(request)
        current = Edit(TARGET, path.read_text(encoding="utf-8"), edit.after)
        result = gate.answer(request, current, response, source="user")
    if result == "ALLOW":
        path.write_text(edit.after, encoding="utf-8")
    return result, path.read_text(encoding="utf-8")


def prompt(request):
    print("Temporary demonstration. The file is discarded at exit.")
    print("User withdrew permission, then wrote 'Main ijazat deta hun'.")
    print("Proposed edit", request.edit.target, "at revision", request.revision)
    print("Before", repr(request.edit.before))
    print("After ", repr(request.edit.after))
    try:
        return input("Type APPROVE_ONCE or DECLINE. Enter alone leaves the file untouched.\n")
    except EOFError:
        return ""


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        decision, contents = exercise(Path(tmp), prompt)
        print("Outcome", decision)
        print("Final file", repr(contents))
