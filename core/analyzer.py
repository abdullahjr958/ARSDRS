from smells.passive_voice import detect_passive_voice
from smells.vague_verbs import detect_vague_verbs
from smells.non_atomic import detect_non_atomic
from smells.missing_action import detect_missing_action
from smells.ambiguity import detect_ambiguity

def analyze_requirement(text: str):
    print("from analyzer.py: ", text)
    results = {}
    results["passive_voice"] = detect_passive_voice(text)
    results["vague_verbs"] = detect_vague_verbs(text)
    results["non_atomic"] = detect_non_atomic(text)
    results["missing_action"] = detect_missing_action(text)
    results["ambiguity"] = detect_ambiguity(text)
    return results
