import pytest

from src.core.repository import Repository

@pytest.fixture
def repo(tmp_path):
    repository = Repository(tmp_path)
    repository.initialize()
    return repository

def test_sort_files(repo, tmp_path):
    for filename in ["zebra.txt", "apple.txt", "mango.txt"]:
        file = tmp_path / filename
        file.write_text("Test content")

    result = repo.sort_files("merge")

    assert result == ["apple.txt", "mango.txt", "zebra.txt"]

def test_sort_branches(repo):
    repo.create_branch("zebra")
    repo.create_branch("apple")

    result = repo.sort_branches("quick")

    assert result == ["apple", "main", "zebra"]

def test_sort_commits(repo, tmp_path):
    file1 = tmp_path / "first.txt"
    file1.write_text("First")

    repo.add_file(file1)
    repo.create_commit("First commit")

    file2 = tmp_path / "second.txt"
    file2.write_text("Second")

    repo.add_file(file2)
    repo.create_commit("Second commit")

    result = repo.sort_commits("merge")

    timestamps = [commit["timestamp"] for commit in result]

    assert timestamps == sorted(timestamps)

@pytest.mark.parametrize(
    "algorithm",
    ["bubble", "insertion", "merge", "quick"]
)
def test_sort_files_algorithms(repo, tmp_path, algorithm):
    for filename in ["z.txt", "a.txt", "m.txt"]:
        file = tmp_path / filename
        file.write_text("Test")

    result = repo.sort_files(algorithm)

    assert result == ["a.txt", "m.txt", "z.txt"]