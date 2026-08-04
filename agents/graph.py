"""LangGraph orchestration for the performance analysis pipeline.

Graph shape:

    START -> profiler -> optimizer -> END

`profiler` identifies bottlenecks in the submitted code; `optimizer` turns
those bottlenecks into concrete recommendations. Kept as two nodes (rather
than one combined call) so each step can be independently tested, cached, or
swapped for a different model/prompt without touching the other.
"""

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from agents.nodes.optimizer import optimize_code
from agents.nodes.profiler import profile_code
from agents.state import PerformanceAnalysisState


def build_analysis_graph() -> CompiledStateGraph:
    graph = StateGraph(PerformanceAnalysisState)
    graph.add_node("profiler", profile_code)
    graph.add_node("optimizer", optimize_code)
    graph.add_edge(START, "profiler")
    graph.add_edge("profiler", "optimizer")
    graph.add_edge("optimizer", END)
    return graph.compile()


_compiled_graph: CompiledStateGraph | None = None


def get_analysis_graph() -> CompiledStateGraph:
    """Return a process-wide cached compiled graph."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_analysis_graph()
    return _compiled_graph
