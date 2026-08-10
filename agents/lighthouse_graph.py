"""LangGraph orchestration for the Lighthouse report analysis pipeline.

Graph shape:

    START -> lighthouse_analyzer -> END

Kept as its own graph (rather than folding into the code-analysis graph in
agents/graph.py) since it has a different input/output shape and shares no
steps with the code profiler/optimizer pipeline.
"""

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from agents.nodes.lighthouse_analyzer import analyze_lighthouse_report
from agents.state import LighthouseAnalysisState


def build_lighthouse_analysis_graph() -> CompiledStateGraph:
    graph = StateGraph(LighthouseAnalysisState)
    graph.add_node("lighthouse_analyzer", analyze_lighthouse_report)
    graph.add_edge(START, "lighthouse_analyzer")
    graph.add_edge("lighthouse_analyzer", END)
    return graph.compile()


_compiled_graph: CompiledStateGraph | None = None


def get_lighthouse_analysis_graph() -> CompiledStateGraph:
    """Return a process-wide cached compiled graph."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_lighthouse_analysis_graph()
    return _compiled_graph
