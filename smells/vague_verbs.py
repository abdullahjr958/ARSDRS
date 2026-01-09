# smells/vague_verbs.py
from typing import Dict
from core.preprocess import preprocess

# Base weak verbs
VAGUE_VERBS = {
    "handle", "process", "manage", "support",
    "perform", "ensure", "allow", "deal", "execute",
    "do", "operate", "maintain"
}

# Verbs often acceptable with proper complement / modal
CONTEXT_SAFE_VERBS = {"allow", "support", "enable"}

MODALS = {"shall", "must", "should", "will", "may", "can"}

def _has_modal(doc):
    # check for modal auxiliaries or modal lemmas
    for tok in doc:
        if tok.tag_ in ("MD",) or tok.lemma_.lower() in MODALS:
            return True
    return False

def _has_to_infinitive_after(token):
    # check for pattern 'allow ... to VERB' or xcomp structures
    for right in token.rights:
        if right.text.lower() == "to":
            for r2 in right.rights:
                if r2.pos_ == "VERB":
                    return True
        if right.dep_ in ("xcomp", "ccomp") and right.pos_ == "VERB":
            return True
    # fallback scan small window
    doc = token.doc
    idx = token.i
    for i in range(idx+1, min(len(doc), idx+5)):
        if doc[i].text.lower() == "to" and i+1 < len(doc) and doc[i+1].pos_ == "VERB":
            return True
    return False

def detect_vague_verbs(text: str) -> Dict:
    doc = preprocess(text)
    found = []
    exemptions = []
    has_modal = _has_modal(doc)

    for token in doc:
        if token.pos_ != "VERB":
            continue
        lemma = token.lemma_.lower()
        if lemma not in VAGUE_VERBS:
            continue

        # context-safe verbs: check for modal + to-infinitive or explicit subj/obj
        if lemma in CONTEXT_SAFE_VERBS:
            if has_modal and _has_to_infinitive_after(token):
                exemptions.append({"verb": token.text, "reason": "modal + to-infinitive detected (explicit action)."})
                continue
            # explicit subject & object + modal -> likely fine
            subj = any(w.dep_ in ("nsubj","nsubjpass") for w in token.lefts)
            dobj = any(w.dep_ in ("dobj","obj","pobj") for w in token.rights)
            if has_modal and subj and dobj:
                exemptions.append({"verb": token.text, "reason": "actor and object present with modal; treated as explicit."})
                continue
            # otherwise flag it
            found.append(token.text)
            continue

        # non-whitelisted vague verbs: check if they have a precise direct object with a domain noun
        dobj = [w for w in token.rights if w.dep_ in ("dobj","obj","pobj")]
        if has_modal and dobj:
            # less severe but still reported
            found.append(token.text)
        else:
            found.append(token.text)

    if found:
        return {"smell": True, "verbs": found, "reason": "Contains vague or weak verbs: " + ", ".join(found), "exemptions": exemptions}
    else:
        return {"smell": False, "verbs": [], "reason": None, "exemptions": exemptions}
