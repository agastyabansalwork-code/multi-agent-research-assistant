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
