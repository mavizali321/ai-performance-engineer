from agents.graph import build_analysis_graph


def test_graph_compiles_with_expected_nodes() -> None:
    graph = build_analysis_graph()
    node_names = set(graph.get_graph().nodes.keys())
    assert {"profiler", "optimizer"}.issubset(node_names)
