# smells/missing_action.py
from typing import Dict
from core.preprocess import preprocess

MODALS = {"shall", "must", "should", "will", "may", "can"}
SYSTEM_ACTORS = {"system", "application", "service", "server", "module", "application"}

def _has_modal(doc):
    for tok in doc:
        if tok.lemma_.lower() in MODALS or tok.tag_ == "MD":
            return True
    return False

def _has_system_actor(doc):
    for tok in doc:
        if tok.lemma_.lower() in SYSTEM_ACTORS:
            return True
    return False

def _has_main_verb(doc):
    return any(tok.pos_ == "VERB" and tok.dep_ == "ROOT" for tok in doc)

def detect_missing_action(text: str) -> Dict:
    """
    Returns:
      - smell: bool
      - reason: explanation
      - details: dict (has_modal, system_actor_present, root_verb_present)
    """
    doc = preprocess(text)
    has_modal = _has_modal(doc)
    system_present = _has_system_actor(doc)
    root_verb = _has_main_verb(doc)

    # If no root verb then it's incomplete
    if not root_verb:
        return {"smell": True, "reason": "No main verb detected — requirement incomplete.", "details": {"has_modal": has_modal, "system_present": system_present}}

    # If modal present and system actor present -> likely OK
    if has_modal and system_present:
        return {"smell": False, "reason": None, "details": {"has_modal": has_modal, "system_present": system_present}}

    # If modal present but no system actor -> check if subject is explicit (e.g., 'user' or other actor)
    if has_modal and not system_present:
        # check for explicit subject 'the user' etc.
        subj_exists = any(tok.dep_ in ("nsubj","nsubjpass") for tok in doc)
        if subj_exists:
            # If subject present but not system, still might be fine; flag as medium severity
            return {"smell": True, "reason": "Modal present but system actor not explicit; actor may be ambiguous.", "details": {"has_modal": has_modal, "system_present": system_present}}
        else:
            return {"smell": True, "reason": "Modal present but no subject found; requirement may be ambiguous.", "details": {"has_modal": has_modal, "system_present": system_present}}

    # No modal: check if sentence is imperative or has explicit 'The system' + root verb
    if not has_modal:
        if system_present:
            # If system actor and a root verb exist, accept (e.g., "The system logs the event.")
            return {"smell": False, "reason": None, "details": {"has_modal": has_modal, "system_present": system_present}}
        # check for imperative form: sentence starting with VERB (token 0)
        doc_text = doc.text.strip()
        first = doc[0]
        if first.pos_ == "VERB" and first.tag_ in ("VB",):
            # imperative (e.g., "Validate the input.") — acceptable in some contexts
            return {"smell": False, "reason": None, "details": {"has_modal": has_modal, "system_present": system_present}}
        # passive with missing agent
        has_passive = any(tok.dep_ in ("nsubjpass","auxpass") for tok in doc)
        if has_passive and not system_present:
            return {"smell": True, "reason": "Passive construction with no clear actor; actor may be missing.", "details": {"has_modal": has_modal, "system_present": system_present}}
        # default: no modal and no explicit system actor -> missing system action
        return {"smell": True, "reason": "No modal and no explicit system actor; missing clear system action.", "details": {"has_modal": has_modal, "system_present": system_present}}

    # fallback
    return {"smell": False, "reason": None, "details": {"has_modal": has_modal, "system_present": system_present}}
