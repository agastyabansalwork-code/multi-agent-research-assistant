"""
agents.py
The three agents in the pipeline. Each is a plain function: (state) -> dict
of state updates. Kept deliberately simple and inspectable — no hidden
magic — so every step can be explained line-by-line in an interview.
"""

import re
from llm_client import LLMClient
from search_tool import search

llm = LLMClient()


def planner_agent(question: str) -> list[str]:
    """
    Decomposes a broad business question into 3-4 concrete sub-questions.
    This directly mirrors the JD's "define, decompose, and frame complex
    cross-domain challenges" responsibility.
    """
    prompt = f"""You are a business strategy consultant. Break the following
business question into exactly 4 concrete, independently-researchable
sub-questions covering: market size/demand, competitive landscape,
regulatory/operational risk, and financial/investment considerations.
Return ONLY a numbered list, one sub-question per line.

Business question: {question}
"""
    raw = llm.generate(prompt)

    # Try to parse a numbered list out of the LLM response
    lines = [l.strip() for l in raw.split("\n") if l.strip()]
    parsed = [re.sub(r"^\d+[\.\)]\s*", "", l) for l in lines if re.match(r"^\d+[\.\)]", l)]

    if len(parsed) >= 3:
        return parsed[:4]

    # Deterministic fallback decomposition — guarantees the pipeline always
    # has 4 well-formed sub-questions even if the LLM step didn't return a
    # clean numbered list (e.g. template-fallback mode).
    return [
        f"What is the current market size and demand trend for: {question}?",
        f"Who are the key competitors and what is the competitive landscape for: {question}?",
        f"What regulatory, operational, or supply-chain risks apply to: {question}?",
        f"What are the financial and investment considerations for: {question}?",
    ]


def research_agent(sub_question: str) -> dict:
    """
    Answers ONE sub-question using (a) live web search for grounding
    sources, then (b) an LLM call that must reason using those sources.
    Each research agent is stateless and independent — this is what makes
    the step "multi-step AI orchestration" rather than one long prompt.
    """
    results = search(sub_question, max_results=4)
    sources_block = "\n".join(
        f"- {r.get('title', 'source')}: {r.get('body', '')[:200]}" for r in results
    )

    prompt = f"""Using the source snippets below, write a concise 3-4 sentence
answer to the sub-question. Be specific and note any numbers if present. If
sources are placeholders/unavailable, say so plainly rather than inventing facts.

Sub-question: {sub_question}

Source snippets:
{sources_block}
"""
    answer = llm.generate(prompt)

    return {
        "sub_question": sub_question,
        "answer": answer,
        "sources": [{"title": r.get("title", ""), "url": r.get("href", "")} for r in results],
    }


def synthesizer_agent(question: str, research_outputs: list[dict]) -> str:
    """
    Merges all research agent outputs into one structured business memo.
    This is the "decide" step — turning N independent findings into ONE
    coherent recommendation, the same "translate into AI-solvable output
    for a non-technical audience" idea as Project 1's decision layer.
    """
    findings_block = "\n\n".join(
        f"Q: {r['sub_question']}\nA: {r['answer']}" for r in research_outputs
    )

    prompt = f"""You are a senior strategy consultant. Using the research
findings below, write a structured business memo answering the original
question. Use these exact section headers: Executive Summary, Market
Opportunity, Competitive Landscape, Key Risks, Recommendation.

Original question: {question}

Research findings:
{findings_block}
"""
    return llm.generate(prompt, max_tokens=800)
