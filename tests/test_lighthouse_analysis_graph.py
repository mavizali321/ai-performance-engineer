from agents.lighthouse_graph import build_lighthouse_analysis_graph


def test_graph_compiles_with_expected_nodes() -> None:
    graph = build_lighthouse_analysis_graph()
    node_names = set(graph.get_graph().nodes.keys())
    assert "lighthouse_analyzer" in node_names
