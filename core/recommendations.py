# core/recommendations.py
from typing import Dict, List

def recommend_passive(pv_result: Dict, original: str) -> List[str]:
    recs = []
    if not pv_result or not pv_result.get("smell"):
        return recs
    recs.append("Avoid passive voice when it hides the actor. Prefer active voice with explicit actors.")
    if not pv_result.get("has_agent") and not pv_result.get("system_present"):
        recs.append("The actor is unclear. Add who performs the action (e.g., 'The system shall ...').")
    if pv_result.get("pattern") == "get-passive":
        recs.append("Replace 'get + past participle' with an active form (e.g., 'The system shall process X' instead of 'X gets processed').")
    return recs

def recommend_vague(vv_result: Dict, original: str) -> List[str]:
    verbs = vv_result.get("verbs", [])
    exemptions = vv_result.get("exemptions", [])
    suggestions = []

    # If there are only exemptions (no verbs), explain why it's okay
    if not verbs and exemptions:
        for ex in exemptions:
            suggestions.append(f"'{ex['verb']}' appears acceptable here: {ex['reason']}")
        return suggestions

    if verbs:
        suggestions.append(f"Avoid vague verbs like: {', '.join(verbs)}.")
        suggestions.append("Replace them with precise, testable verbs (e.g., 'validate', 'store', 'calculate', 'send').")
        suggestions.append("If you must use a general verb, add clarifying words (e.g., 'process' -> 'process payment records by applying X rules').")
    return suggestions

def recommend_non_atomic(na_result: Dict, original: str) -> List[str]:
    suggestions = []
    if not na_result or not na_result.get("smell"):
        return suggestions
    suggestions.append("Split the requirement into separate single-action requirements when the actions are independent.")
    suggestions.append("If actions are part of the same workflow (e.g., validate then store), consider describing them as ordered steps in a single feature but keep separate requirements for each system response.")
    return suggestions

def recommend_missing_action(ma_result: Dict, original: str) -> List[str]:
    suggestions = []
    if not ma_result or not ma_result.get("smell"):
        return suggestions
    suggestions.append("Specify who performs the action (e.g., 'The system shall ...').")
    if not ma_result.get("details", {}).get("has_modal"):
        suggestions.append("Use modal verbs such as 'shall' or 'must' to express system obligations.")
    else:
        suggestions.append("Clarify the actor if modal is present but actor is ambiguous.")
    return suggestions

def generate_recommendations(results: Dict, original: str) -> List[str]:
    recs = []
    recs.extend(recommend_passive(results.get("passive_voice", {}), original))
    recs.extend(recommend_vague(results.get("vague_verbs", {}), original))
    recs.extend(recommend_non_atomic(results.get("non_atomic", {}), original))
    recs.extend(recommend_missing_action(results.get("missing_action", {}), original))

    # deduplicate and keep order
    unique = []
    for r in recs:
        if r not in unique:
            unique.append(r)
    return unique
