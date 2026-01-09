import streamlit as st
from core.analyzer import analyze_requirement
from core.recommendations import generate_recommendations
from core.preprocess import get_nlp
import time

# Page config
st.set_page_config(page_title="ARSDRS", page_icon="🧪", layout="centered")
nlp = None
st.markdown("""
    <style>
    textarea {
        border: 2px solid #4A90E2 !important;
        border-radius: 8px !important;
    }
    </style>
""", unsafe_allow_html=True)


def load_model():
    if "nlp" not in st.session_state:
        with st.spinner("Loading NLP model (this runs once)..."):
            st.session_state["nlp"] = get_nlp()
    return st.session_state["nlp"]


def analyze_and_display(text: str):
    if not text.strip():
        st.warning("Please enter a requirement sentence to analyze.")
        return

    with st.spinner("Analyzing requirement..."):
        start = time.time()
        result = analyze_requirement(text)
        elapsed = time.time() - start

    st.markdown("### Analysis Results")
    any_smell = False

    # ============================================================
    # PASSIVE VOICE
    # ============================================================
    pv = result.get("passive_voice", {})
    if pv.get("smell"):
        any_smell = True
        st.error("🔍 Passive voice detected")
        st.write(f"**Pattern:** {pv.get('pattern')}")
        st.write(f"**Reason:** {pv.get('reason')}")
        if pv.get("examples"):
            st.write("**Example(s):**")
            for ex in pv["examples"]:
                st.write(f"- {ex}")
        st.write(f"**Has agent:** {pv.get('has_agent')}")
        st.write(f"**System actor present:** {pv.get('system_present')}")
    else:
        st.success("✅ No passive voice detected")

    # ============================================================
    # VAGUE VERBS
    # ============================================================
    vv = result.get("vague_verbs", {})
    if vv.get("smell"):
        any_smell = True
        st.error("🔍 Vague / Imprecise verb(s) detected")
        verbs = vv.get("verbs", [])
        exemptions = vv.get("exemptions", [])

        st.write(f"**Verb(s):** {', '.join(verbs) if verbs else '—'}")
        st.write(f"**Reason:** {vv.get('reason')}")

        if exemptions:
            st.info("**Exemptions (acceptable due to context):**")
            for ex in exemptions:
                st.write(f"- **{ex['verb']}** → {ex['reason']}")

    else:
        exemptions = vv.get("exemptions", [])
        if exemptions:
            st.info("✔ Detected potentially vague verbs, but context made them acceptable:")
            for ex in exemptions:
                st.write(f"- **{ex['verb']}** → {ex['reason']}")
        else:
            st.success("✅ No vague verbs detected")

    # ============================================================
    # NON-ATOMIC REQUIREMENTS
    # ============================================================
    na = result.get("non_atomic", {})
    if na.get("smell"):
        any_smell = True
        st.error("🔍 Non-atomic requirement detected")
        st.write(f"**Reason:** {na.get('reason')}")
        st.write(f"**Estimated action count:** {na.get('count')}")
        st.write("**Action groups detected:**")
        for group in na.get("actions", []):
            st.write(f"- {', '.join(group)}")
    else:
        st.success("✅ Requirement appears atomic (single action or tightly related actions)")

    # ============================================================
    # MISSING SYSTEM ACTION
    # ============================================================
    ma = result.get("missing_action", {})
    if ma.get("smell"):
        any_smell = True
        st.error("🔍 Missing system action detected")
        st.write(f"**Reason:** {ma.get('reason')}")

        details = ma.get("details", {})
        st.write("**Details:**")
        st.write(f"- Modal verb present: {details.get('has_modal')}")
        st.write(f"- System actor present: {details.get('system_present')}")
    else:
        st.success("✅ System action / modal verb is present and clear")

    # ============================================================
    # AMBIGUITY / SUBJECTIVITY
    # ============================================================
    amb = result.get("ambiguity", {})
    if amb.get("smell"):
        st.error("🔍 Ambiguity detected (vague or subjective terms)")
        for w, kind in amb.get("words", []):
            st.write(f"- **{w}** ({kind})")
        for p in amb.get("phrases", []):
            st.write(f"- **{p}** (open-ended phrase)")
        st.write(f"**Reason:** {amb.get('reason')}")
    else:
        st.success("✅ No ambiguous or subjective terms detected")

    # ============================================================
    # RECOMMENDATIONS
    # ============================================================
    st.markdown("### Recommendations")
    recs = generate_recommendations(result, text)

    if recs:
        for i, r in enumerate(recs, start=1):
            st.write(f"**{i}.** {r}")
    else:
        st.write("No recommendations. Requirement looks good!")

    st.caption(f"Analysis completed in {elapsed:.2f}s (model already loaded).")


def main():
    st.title("ARSDRS — Requirement Smell Detector")
    st.write(
        "Paste a single requirement sentence below and click **Analyze**. "
        "The tool highlights common requirement smells and suggests improvements."
    )

    load_model()

    text = st.text_area(
        "Enter requirement sentence", height=140, placeholder="e.g. When the user submits the form, the system shall store the data."
    )

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Analyze"):
            analyze_and_display(text)

    # Example sentences
    st.markdown("---")
    st.markdown("#### Example sentence (click to copy):")
    examples = [
        "User data is processed and stored when submitted.",
        "When the user clicks the button, the system shall send an email.",
        "The system should handle the input and update the database.",
        "If an error occurs, the admin is notified and corrective action is taken.",
    ]
    for ex in examples:
        st.code(ex, language="text")

    st.markdown("---")
    st.write("Built with spaCy and Streamlit - Muhammad Abdullah (Bahria University)")

if __name__ == "__main__":
    main()
