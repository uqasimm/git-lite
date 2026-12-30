import pytest

from src.core.repository import Repository

@pytest.fixture
def repo(tmp_path):
    repository = Repository(tmp_path)
    repository.initialize()
    return repository

def test_initialize_repository(tmp_path):
    repository = Repository(tmp_path)

    repository.initialize()

    assert repository.is_initialized()
    assert (tmp_path / ".gitlite" / "commits.json").is_file()
    assert (tmp_path / ".gitlite" / "branches.json").is_file()
    assert (tmp_path / ".gitlite" / "staging.json").is_file()
    assert (tmp_path / ".gitlite" / "objects").is_dir()
    assert repository.get_current_branch() == "main"

def test_initialize_existing_repository_raises_error(repo):
    with pytest.raises(FileExistsError):
        repo.initialize()

def test_add_and_get_staged_file(repo, tmp_path):
    file_path = tmp_path / "hello.txt"
    file_path.write_text("Hello Git-Lite!", encoding="utf-8")

    repo.add_file(file_path)

    assert repo.get_staged_files() == ["hello.txt"]

def test_add_file_outside_repository_raises_error(repo, tmp_path):
    outside_file = tmp_path.parent / "outside_gitlite_test.txt"
    outside_file.write_text("outside", encoding="utf-8")

    try:
        with pytest.raises(ValueError, match="outside the repository"):
            repo.add_file(outside_file)
    finally:
        outside_file.unlink(missing_ok=True)

def test_add_nonexistent_file_raises_error(repo, tmp_path):
    with pytest.raises(FileNotFoundError):
        repo.add_file(tmp_path / "missing.txt")

def test_unstage_file(repo, tmp_path):
    file_path = tmp_path / "hello.txt"
    file_path.write_text("Hello", encoding="utf-8")
    repo.add_file(file_path)

    repo.unstage_file("hello.txt")

    assert repo.get_staged_files() == []

def test_create_commit_and_clear_staging(repo, tmp_path):
    file_path = tmp_path / "hello.txt"
    file_path.write_text("First version", encoding="utf-8")
    repo.add_file(file_path)

    commit = repo.create_commit("Add hello file")

    assert commit.message == "Add hello file"
    assert commit.id
    assert commit.parent_id == ""
    assert repo.get_staged_files() == []
    assert repo.log()[0]["id"] == commit.id

def test_create_commit_with_empty_message_raises_error(repo, tmp_path):
    file_path = tmp_path / "hello.txt"
    file_path.write_text("Hello", encoding="utf-8")
    repo.add_file(file_path)

    with pytest.raises(ValueError, match="Commit message cannot be empty"):
        repo.create_commit("   ")

def test_create_commit_without_staged_files_raises_error(repo):
    with pytest.raises(ValueError, match="Nothing to commit"):
        repo.create_commit("Empty commit")

def test_status_reports_untracked_staged_and_modified_files(repo, tmp_path):
    tracked_file = tmp_path / "tracked.txt"
    tracked_file.write_text("original", encoding="utf-8")
    repo.add_file(tracked_file)
    repo.create_commit("Track file")

    tracked_file.write_text("changed", encoding="utf-8")

    untracked_file = tmp_path / "new.txt"
    untracked_file.write_text("new", encoding="utf-8")

    result = repo.status()

    assert result["modified"] == ["tracked.txt"]
    assert result["untracked"] == ["new.txt"]
    assert result["staged"] == []
    assert result["deleted"] == []

    repo.add_file(untracked_file)
    result = repo.status()

    assert result["staged"] == ["new.txt"]

def test_create_and_list_branch(repo, tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("content", encoding="utf-8")
    repo.add_file(file_path)
    repo.create_commit("Initial commit")

    repo.create_branch("feature")

    branches = repo.list_branches()

    assert "main" in branches
    assert "feature" in branches
    assert branches["feature"] == branches["main"]
    assert repo.get_current_branch() == "main"

def test_create_duplicate_branch_raises_error(repo):
    with pytest.raises(ValueError, match="Branch already exists"):
        repo.create_branch("main")

def test_switch_branch_restores_branch_snapshot(repo, tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("main version", encoding="utf-8")
    repo.add_file(file_path)
    repo.create_commit("Initial commit")

    repo.create_branch("feature")
    repo.switch_branch("feature")

    file_path.write_text("feature version", encoding="utf-8")
    repo.add_file(file_path)
    repo.create_commit("Feature change")

    repo.switch_branch("main")

    assert repo.get_current_branch() == "main"
    assert file_path.read_text(encoding="utf-8") == "main version"

    repo.switch_branch("feature")

    assert file_path.read_text(encoding="utf-8") == "feature version"

def test_switch_to_nonexistent_branch_raises_error(repo):
    with pytest.raises(ValueError, match="Branch does not exist"):
        repo.switch_branch("missing")

def test_restore_file_from_previous_commit(repo, tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("version one", encoding="utf-8")
    repo.add_file(file_path)
    first_commit = repo.create_commit("First version")

    file_path.write_text("version two", encoding="utf-8")
    repo.add_file(file_path)
    repo.create_commit("Second version")

    repo.restore_file("file.txt", first_commit.id)

    assert file_path.read_text(encoding="utf-8") == "version one"

def test_restore_all_from_previous_commit(repo, tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("version one", encoding="utf-8")
    repo.add_file(file_path)
    first_commit = repo.create_commit("First version")

    file_path.write_text("version two", encoding="utf-8")
    repo.add_file(file_path)
    repo.create_commit("Second version")

    repo.restore_all(first_commit.id)

    assert file_path.read_text(encoding="utf-8") == "version one"
    assert repo.get_staged_files() == []

def test_undo_last_commit_keeps_changes_staged(repo, tmp_path):
    file_path = tmp_path / "file.txt"

    file_path.write_text("version one", encoding="utf-8")
    repo.add_file(file_path)

    first_commit = repo.create_commit("First version")

    file_path.write_text("version two", encoding="utf-8")
    repo.add_file(file_path)

    repo.create_commit("Second version")

    repo.undo_last_commit()

    assert file_path.read_text(encoding="utf-8") == "version two"

    assert repo.log()[0]["id"] == first_commit.id

    status = repo.status()
    assert "file.txt" in status["staged"]

def test_get_commit_returns_saved_commit(repo, tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("content", encoding="utf-8")
    repo.add_file(file_path)
    commit = repo.create_commit("Find this commit")

    found = repo.get_commit(commit.id)

    assert found["id"] == commit.id
    assert found["message"] == "Find this commit"

def test_build_commit_graph_contains_commit_and_parent_edge(repo, tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("one", encoding="utf-8")
    repo.add_file(file_path)
    first = repo.create_commit("First")

    file_path.write_text("two", encoding="utf-8")
    repo.add_file(file_path)
    second = repo.create_commit("Second")

    graph = repo.build_commit_graph()

    assert first.id in graph.vertices
    assert second.id in graph.vertices

    first_index = graph.vertices.index(first.id)
    second_index = graph.vertices.index(second.id)

    assert second_index in graph.adjacency_list[first_index]

def test_operations_before_initialization_raise_error(tmp_path):
    repository = Repository(tmp_path)

    with pytest.raises(RuntimeError, match="Repository is not initialized"):
        repository.add_file(tmp_path / "file.txt")