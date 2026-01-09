# smells/passive_voice.py
from typing import Dict
from core.preprocess import preprocess

AGENT_DEPS = {"agent", "obl", "pobj"}  # tokens that may indicate agent (approx)

def detect_passive_voice(text: str) -> Dict:
    """
    Returns dict with keys:
      - smell: bool
      - pattern: 'canonical'|'get-passive'|'none'
      - has_agent: bool
      - sentence: str
      - reason: explanation
      - examples: list (optional token examples)
    """
    doc = preprocess(text)
    sent = list(doc.sents)[0].text if list(doc.sents) else text
    print("doc from passive_voice.py: ", doc)
    print("sent from passive_voice.py: ", doc.sents)

    found = False
    pattern = "none"
    has_agent = False
    examples = []

    for token in doc:
        # canonical passive markers: nsubjpass or auxpass
        if token.dep_ in ("nsubjpass", "auxpass"):
            found = True
            pattern = "canonical"
            # look for 'by' agent phrase
            for tok in doc:
                if tok.dep_ == "agent" or (tok.text.lower() == "by" and tok.head.pos_ == "VERB"):
                    has_agent = True
                    break
            examples.append(token.text)

        # also catch 'get' + past participle (get-passive)
        if token.lemma_.lower() == "get" and token.pos_ == "AUX":
            # check right children for past participle
            for r in token.rights:
                if r.tag_ in ("VBN",):
                    found = True
                    pattern = "get-passive"
                    examples.append(f"{token.text} {r.text}")
                    # agent check similar
                    for tok in doc:
                        if tok.dep_ == "agent" or (tok.text.lower() == "by" and tok.head.pos_ == "VERB"):
                            has_agent = True
                            break

    # Heuristic: if 'is'/'was'/'were' + VBN exists but no nsubjpass flagged,
    # treat as passive-like (to catch some cases)
    if not found:
        for token in doc:
            if token.lemma_.lower() in ("be",) and token.tag_ in ("VBZ", "VBD", "VBP") :
                # check next for VBN
                for r in token.rights:
                    if r.tag_ == "VBN":
                        found = True
                        pattern = "be-VBN"
                        examples.append(f"{token.text} {r.text}")
                        break
                if found:
                    break

    # Final decision: often requirements mention 'the system' as subject even in passive
    # If passive detected but system is explicit actor elsewhere, reduce severity (not considered missing actor)
    system_actors = {"system", "application", "service", "server", "module"}
    system_present = any(tok.lemma_.lower() in system_actors for tok in doc)

    # Compose result
    if found:
        reason = "Passive voice construction detected."
        if has_agent:
            reason += " Agent ('by' phrase) present."
        elif system_present:
            reason += " System actor appears in sentence; agent may be implied."
        else:
            reason += " No agent found — actor may be missing."

        return {
            "smell": True,
            "pattern": pattern,
            "has_agent": has_agent,
            "system_present": system_present,
            "sentence": sent,
            "reason": reason,
            "examples": examples
        }

    return {"smell": False, "pattern": "none", "sentence": sent}
