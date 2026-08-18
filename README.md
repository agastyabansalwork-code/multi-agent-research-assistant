# Multi-Agent Business Research Assistant

A LangGraph-orchestrated multi-agent pipeline that takes a broad business
question and produces a structured recommendation memo — decomposing it,
researching each part independently (with live web search), then
synthesizing one coherent answer.

## Why this project
This directly targets the most distinctive line in the job description:
**"agentic workflows and multi-step AI orchestration."** It's also a
concrete demonstration of "define, decompose, and frame complex
cross-domain challenges" — the Planner agent's entire job.

## Architecture
```
                    ┌──────────────┐
   question ──────▶ │ Planner Agent │──▶ 4 sub-questions
                    └──────────────┘         │
                                              ▼
                          ┌─────────────────────────────┐
                          │   Research Agents (x4)        │
                          │   each: web search -> LLM      │
                          └─────────────────────────────┘
                                              │
                                              ▼
                                    ┌──────────────────┐
                                    │ Synthesizer Agent │──▶ structured memo
                                    └──────────────────┘
```
Built as a real **LangGraph** `StateGraph`: `plan → research → synthesize → END`,
with a typed state dict passed between nodes — not just three functions
called in sequence.

## Free/open-source, by design
- **Orchestration:** LangGraph (open-source, part of LangChain)
- **Web search:** `ddgs` (DuckDuckGo search) — free, no API key
- **LLM:** pluggable — [Ollama](https://ollama.com) (free, runs locally, no
  API key) is the intended real backend. A clearly-labelled template
  fallback lets the graph run even with no local model installed, for
  environments without GPU/download access.

## Run it
```bash
pip install -r requirements.txt

# Option A — real LLM output (recommended):
#   1. Install Ollama: https://ollama.com
#   2. ollama pull llama3.2
#   3. export LLM_BACKEND=ollama
streamlit run app.py

# Option B — no local LLM (orchestration still fully real, text is a
# labelled placeholder):
streamlit run app.py
```

## How to explain this in 90 seconds
"I built a multi-agent pipeline with LangGraph — a Planner agent breaks a
broad business question into four sub-questions covering market,
competition, risk, and financials. Each sub-question goes to an independent
Research agent that does a live web search and reasons over the results.
A Synthesizer agent then merges all four findings into one structured memo
with an executive summary and recommendation. It's built as an actual state
graph, not a single long prompt, so I can inspect or extend each step —
for example, adding a branch that triggers deeper risk research if the
risk section flags something serious. I used Ollama for the local LLM so
the whole thing runs free with no API key."

## What to say if asked "did you use ChatGPT/OpenAI for this?"
No — every model call goes through a swappable client (`llm_client.py`)
that talks to a **local, free, open-source model via Ollama**, not a paid
API. That was a deliberate choice to keep the project fully free to build
and run, and it maps directly onto how MathCo's JD talks about "emerging
AI frameworks" rather than any single vendor.
