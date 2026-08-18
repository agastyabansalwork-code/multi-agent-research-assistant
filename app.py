"""
app.py — client-facing demo of the multi-agent research pipeline.
Run with: streamlit run app.py

Shows the FULL agent trace (planner output, each researcher's answer +
sources, final memo) — deliberately not hiding the intermediate steps,
because "show your work" is exactly what makes an agentic system trustworthy
to a business stakeholder, and it's also what you'll want to point at
during the technical interview.
"""

import sys
import os
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from graph import run_pipeline  # noqa: E402
from llm_client import LLMClient  # noqa: E402

st.set_page_config(page_title="Multi-Agent Business Research Assistant", layout="wide")

st.title("🧭 Multi-Agent Business Research Assistant")
st.caption(
    "Planner agent decomposes your question -> Research agents investigate "
    "each part in parallel -> Synthesizer agent writes the final memo."
)

backend_note = LLMClient().backend
if backend_note != "ollama":
    st.info(
        "Running in **template fallback mode** (no local LLM connected) — "
        "the orchestration graph below is fully real, but generated text is "
        "a placeholder. Set `LLM_BACKEND=ollama` (after installing Ollama "
        "locally and pulling a model) to see real generated analysis. "
        "See README for setup.",
        icon="ℹ️",
    )

question = st.text_input(
    "Business question",
    value="Should we enter the EV charging market in India?",
)

if st.button("Run multi-agent research", type="primary"):
    with st.spinner("Planner agent decomposing the question..."):
        result = run_pipeline(question)

    st.subheader("1️⃣ Planner Agent — Decomposition")
    for i, sq in enumerate(result["sub_questions"], 1):
        st.write(f"**{i}.** {sq}")

    st.subheader("2️⃣ Research Agents — Independent Findings")
    tabs = st.tabs([f"Sub-Q {i+1}" for i in range(len(result["research_outputs"]))])
    for tab, r in zip(tabs, result["research_outputs"]):
        with tab:
            st.markdown(f"**Question:** {r['sub_question']}")
            st.write(r["answer"])
            if r["sources"]:
                st.caption("Sources consulted:")
                for s in r["sources"]:
                    if s["url"]:
                        st.caption(f"- [{s['title']}]({s['url']})")

    st.subheader("3️⃣ Synthesizer Agent — Final Memo")
    st.markdown(result["memo"])

st.markdown("---")
with st.expander("How this works (for the interviewer)"):
    st.markdown("""
**Orchestration:** built with LangGraph as an explicit state machine —
`plan -> research -> synthesize -> END` — not a single long prompt. State
(question, sub-questions, research outputs, memo) is passed as a typed
dict between nodes, matching how production multi-agent systems are
structured.

**Why decompose at all?** A single LLM call asked to "research the EV
charging market and give me a recommendation" tends to produce shallow,
generic output. Splitting into 4 independently-researched sub-questions
(market, competition, risk, financials) — each grounded in its own web
search — produces a more specific and auditable result, and mirrors how a
real analyst would delegate the work.

**LLM backend:** pluggable. Real backend is Ollama (free, local, no API
key). A template fallback exists only so this graph is runnable without a
local model installed — it never pretends to be a real model output.
""")
