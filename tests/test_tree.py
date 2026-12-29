from src.dsa.tree import Tree

def test_add_file():
    tree = Tree()

    node = tree.add_path("src/main.py")

    assert node.name == "main.py"
    assert node.is_file is True

def test_add_folder_structure():
    tree = Tree()

    tree.add_path("src/core/hash.py")

    src = tree.search("src")
    core = tree.search("core")

    assert src is not None
    assert core is not None
    assert src.is_file is False
    assert core.is_file is False

def test_search_existing_node():
    tree = Tree()

    tree.add_path("src/main.py")

    assert tree.search("main.py") is not None
    assert tree.search("src") is not None

def test_search_missing_node():
    tree = Tree()

    assert tree.search("missing.py") is None

def test_add_multiple_files():
    tree = Tree()

    tree.add_path("src/main.py")
    tree.add_path("src/utils.py")

    src = tree.search("src")

    assert len(src.children) == 2

def test_add_path_with_backslashes():
    tree = Tree()

    node = tree.add_path("src\\core\\hash.py")

    assert node.name == "hash.py"
    assert tree.search("core") is not None

def test_root_node():
    tree = Tree("Git-Lite")

    assert tree.root.name == "Git-Lite"
    assert tree.root.is_file is False