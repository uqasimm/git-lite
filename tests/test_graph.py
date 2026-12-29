from src.dsa.graph import Graph

def test_add_vertex():
    graph = Graph()

    graph.add_vertex("A")

    assert "A" in graph.vertices
    assert len(graph.vertices) == 1

def test_add_duplicate_vertex():
    graph = Graph()

    graph.add_vertex("A")
    graph.add_vertex("A")

    assert graph.vertices.count("A") == 1
    assert len(graph.adjacency_list) == 1

def test_add_edge():
    graph = Graph()

    graph.add_edge("A", "B")

    assert "A" in graph.vertices
    assert "B" in graph.vertices

    source_index = graph.vertices.index("A")
    destination_index = graph.vertices.index("B")

    assert destination_index in graph.adjacency_list[source_index]

def test_add_duplicate_edge():
    graph = Graph()

    graph.add_edge("A", "B")
    graph.add_edge("A", "B")

    source_index = graph.vertices.index("A")
    destination_index = graph.vertices.index("B")

    assert graph.adjacency_list[source_index].count(destination_index) == 1

def test_dfs_traversal():
    graph = Graph()

    graph.add_edge("A", "B")
    graph.add_edge("A", "C")
    graph.add_edge("B", "D")
    graph.add_edge("C", "E")

    result = graph.dfs("A")

    assert result == ["A", "B", "D", "C", "E"]

def test_bfs_traversal():
    graph = Graph()

    graph.add_edge("A", "B")
    graph.add_edge("A", "C")
    graph.add_edge("B", "D")
    graph.add_edge("C", "E")

    result = graph.bfs("A")

    assert result == ["A", "B", "C", "D", "E"]

def test_dfs_nonexistent_vertex():
    graph = Graph()

    graph.add_edge("A", "B")

    assert graph.dfs("X") == []

def test_bfs_nonexistent_vertex():
    graph = Graph()

    graph.add_edge("A", "B")

    assert graph.bfs("X") == []

def test_graph_with_cycle():
    graph = Graph()

    graph.add_edge("A", "B")
    graph.add_edge("B", "C")
    graph.add_edge("C", "A")

    assert graph.dfs("A") == ["A", "B", "C"]
    assert graph.bfs("A") == ["A", "B", "C"]

def test_display_graph(capsys):
    graph = Graph()

    graph.add_edge("A", "B")
    graph.add_edge("A", "C")

    graph.display_graph()

    captured = capsys.readouterr()

    assert "A -> ['B', 'C']" in captured.out
    assert "B -> []" in captured.out
    assert "C -> []" in captured.out