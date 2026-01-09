# smells/ambiguity.py
from typing import Dict
from core.preprocess import preprocess

VAGUE_ADVERBS = {
    "easily", "quickly", "smoothly", "efficiently", "properly",
    "seamlessly", "reliably", "flexibly"
}

VAGUE_ADJECTIVES = {
    "good", "strong", "robust", "efficient", "flexible",
    "user-friendly", "intuitive", "powerful", "secure",
}

QUANTIFIERS = {
    "many", "several", "few", "numerous", "various"
}

OPEN_PHRASES = [
    "as needed",
    "if possible",
    "where appropriate",
    "as required",
]

def detect_ambiguity(text: str) -> Dict:
    doc = preprocess(text)

    found = []
    phrases_found = []

    # Detect adjectives & adverbs
    for token in doc:
        lemma = token.lemma_.lower()

        if lemma in VAGUE_ADVERBS:
            found.append((token.text, "vague adverb"))

        if lemma in VAGUE_ADJECTIVES:
            found.append((token.text, "vague adjective"))

        if lemma in QUANTIFIERS:
            found.append((token.text, "ambiguous quantifier"))

    # Detect open-ended phrases
    lowered = text.lower()
    for phrase in OPEN_PHRASES:
        if phrase in lowered:
            phrases_found.append(phrase)

    if found or phrases_found:
        return {
            "smell": True,
            "words": found,
            "phrases": phrases_found,
            "reason": "Contains subjective, vague, or untestable terms."
        }

    return {
        "smell": False,
        "words": [],
        "phrases": [],
        "reason": None
    }
