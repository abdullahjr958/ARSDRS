# smells/non_atomic.py
from typing import Dict
from core.preprocess import preprocess

PERMISSION_VERBS = {"allow", "enable", "permit", "authorize", "grant"}

SYSTEM_ACTION_VERBS = {
    "validate", "store", "send", "generate", "calculate", "log",
    "encrypt", "save", "update", "process", "display"
}

def is_to_infinitive(token):
    return token.dep_ in ("xcomp", "ccomp") or (
        token.text.lower() == "to" and 
        token.nbor(1).pos_ == "VERB"
    )


def detect_non_atomic(text: str) -> Dict:
    doc = preprocess(text)

    # Get main verb
    root = [t for t in doc if t.dep_ == "ROOT"]
    if not root:
        return {"smell": False, "count": 1, "reason": "Sentence has no clear root verb.", "actions": []}

    root = root[0]
    root_lemma = root.lemma_.lower()

    # Rule 1: Permission verbs ALWAYS represent a single atomic action
    if root_lemma in PERMISSION_VERBS:
        return {
            "smell": False,
            "count": 1,
            "reason": "Sentence expresses a permission action (atomic by definition).",
            "actions": [[root_lemma]]
        }

    # Collect verbs that qualify as SYSTEM ACTIONS
    action_verbs = []

    for token in doc:
        if token.pos_ != "VERB":
            continue

        lemma = token.lemma_.lower()

        # Skip permission verbs inside the sentence
        if lemma in PERMISSION_VERBS:
            continue

        # Skip verbs inside to-infinitive clauses
        if is_to_infinitive(token):
            continue

        # Skip verbs inside "using", "including", "after", "when", etc. (modifiers)
        if token.dep_ in ("advcl", "acl", "relcl"):
            continue

        # Accept system action verbs
        if lemma in SYSTEM_ACTION_VERBS:
            action_verbs.append(lemma)

    # If no independent system-action verbs detected → atomic
    if len(action_verbs) <= 1:
        return {
            "smell": False,
            "count": 1,
            "reason": "Only one system-relevant action detected.",
            "actions": [action_verbs] if action_verbs else []
        }

    # More than one meaningful system action → non-atomic
    return {
        "smell": True,
        "count": len(action_verbs),
        "reason": "Multiple independent system actions detected.",
        "actions": [[v] for v in action_verbs]
    }
