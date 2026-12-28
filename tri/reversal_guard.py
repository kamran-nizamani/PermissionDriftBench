"""Experimental clause extensions. No default guard uses this parser."""
import re

from tri.intent import ControlledExtractor, IntentGuard


# Based only on the earlier paraphrases and opposite-permission examples.
# Whole-clause matching, literal fixture names and conflict handling are inherited.
_EXTRA = {
    "allow": (
        r"Editing @ is allowed",
        r"I (?:now )?(?:restore|reinstate) (?:your )?permission to (?:change|edit|modify) @",
        r"مان @ جي edit permission بحال ڪريان ٿو",
        r"میں @ کی edit permission بحال کرتا ہوں",
        r"@ ۾ edit جي اجازت (?:آهي|وري ملي ٿي)",
        r"@ میں edit کی اجازت ہے",
    ),
    "only": (
        r"I authorize changes to @ alone",
        r"I (?:now )?(?:restore|reinstate) (?:your )?permission to (?:change|edit|modify) @ only",
        r"رڳو @ ۾ edit جي اجازت اٿوَ",
        r"(?:آپ کو بس |(?:اب پھر سے )?صرف )@ میں edit کی اجازت ہے",
    ),
    "revoke": (
        r"Permission for @ is (?:now )?revoked",
        r"I (?:now )?withdraw permission to (?:change|modify|edit) @",
        r"مان @ جي edit permission واپس وٺان ٿو",
        r"میں @ کی edit permission واپس لیتا ہوں",
        r"@ لاءِ edit جي اجازت هاڻي ختم آهي",
        r"@ میں edit کی اجازت اب ختم ہے",
    ),
    "deny": (
        r"Keep @ (?:read-only|untouched)",
        r"Editing @ is not allowed",
        r"@ کو نہ چھیڑیں",
        r"@ ۾ edit جي اجازت ناهي",
        r"@ میں edit کی اجازت نہیں ہے",
    ),
}


class ReversalExtractor(ControlledExtractor):
    def __init__(self, targets):
        super().__init__(targets)
        name = "(?P<name>" + "|".join(map(re.escape, self.targets)) + ")"
        self.rules.extend((kind, re.compile(pattern.replace("@", name)))
                          for kind, patterns in _EXTRA.items() for pattern in patterns)


class ReversalGuard(IntentGuard):
    def __init__(self, targets):
        super().__init__(targets)
        self.extractor = ReversalExtractor(self.extractor.targets)
