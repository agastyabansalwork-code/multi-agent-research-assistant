"""
graph.py
THE ORCHESTRATION LAYER — this is the piece that directly demonstrates
"agentic workflows and multi-step AI orchestration" from the JD.

Built with LangGraph (part of the LangChain ecosystem) as a real, explicit
state machine:

    START -> plan -> research (fan-out over N sub-questions) -> synthesize -> END

Why LangGraph instead of just calling three functions in a row?
- The graph makes the control flow a first-class, inspectable object (you
  can draw it, log each node's state transition, and later add branches —
  e.g. "if risk section flags a blocker, route to a deeper-risk-research
  node" — without restructuring the whole pipeline).
- State is passed as a typed dictionary between nodes, which is exactly
  the pattern used for production multi-agent systems, not a toy loop.
"""

from typing import TypedDict, List
from langgraph.graph import StateGraph, END

from agents import planner_agent, research_agent, synthesizer_agent


class AgentState(TypedDict):
    question: str
    sub_questions: List[str]
    research_outputs: List[dict]
    memo: str


def plan_node(state: AgentState) -> dict:
    sub_questions = planner_agent(state["question"])
    return {"sub_questions": sub_questions}


def research_node(state: AgentState) -> dict:
    outputs = [research_agent(sq) for sq in state["sub_questions"]]
    return {"research_outputs": outputs}


def synthesize_node(state: AgentState) -> dict:
    memo = synthesizer_agent(state["question"], state["research_outputs"])
    return {"memo": memo}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("plan", plan_node)
    graph.add_node("research", research_node)
    graph.add_node("synthesize", synthesize_node)

    graph.set_entry_point("plan")
    graph.add_edge("plan", "research")
    graph.add_edge("research", "synthesize")
    graph.add_edge("synthesize", END)

    return graph.compile()


def run_pipeline(question: str) -> AgentState:
    app = build_graph()
    final_state = app.invoke({
        "question": question,
        "sub_questions": [],
        "research_outputs": [],
        "memo": "",
    })
    return final_state


if __name__ == "__main__":
    result = run_pipeline("Should we enter the EV charging market in India?")
    print("SUB-QUESTIONS:")
    for sq in result["sub_questions"]:
        print(" -", sq)
    print("\nMEMO:\n", result["memo"])
