import pytest

from src.core.repository import Repository

@pytest.fixture
def repo(tmp_path):
    repository = Repository(tmp_path)
    repository.initialize()

    return repository

def test_linear_search_commit(repo, tmp_path):
    file = tmp_path / "hello.txt"
    file.write_text("Hello Git-Lite!")

    repo.add_file(file)
    repo.create_commit("First commit")

    commits = repo._read_json("commits.json")
    commit_id = list(commits.keys())[0]

    result = repo.search_commit(commit_id)

    assert result is not None
    assert result["id"] == commit_id

def test_linear_search_missing_commit(repo):
    result = repo.search_commit("invalid_id")

    assert result is None

def test_binary_search_commit(repo, tmp_path):
    file1 = tmp_path / "hello.txt"
    file1.write_text("Hello!")

    repo.add_file(file1)
    repo.create_commit("First commit")

    file2 = tmp_path / "second.txt"
    file2.write_text("Second file!")

    repo.add_file(file2)
    repo.create_commit("Second commit")

    commits = repo._read_json("commits.json")
    commit_id = list(commits.keys())[1]

    result = repo.search_commit_binary(commit_id)

    assert result is not None
    assert result["id"] == commit_id

def test_binary_search_missing_commit(repo):
    result = repo.search_commit_binary("invalid_id")

    assert result is None