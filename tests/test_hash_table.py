import pytest
from src.dsa.hash_table import HashTable

def test_put_and_get():
    table = HashTable()

    table.put("name", "Git-Lite")

    assert table.get("name") == "Git-Lite"

def test_update_existing_key():
    table = HashTable()

    table.put("name", "Old")
    table.put("name", "New")

    assert table.get("name") == "New"
    assert table.size() == 1

def test_contains():
    table = HashTable()

    table.put("commit1", "data")

    assert table.contains("commit1")
    assert not table.contains("commit2")

def test_remove():
    table = HashTable()

    table.put("a", 10)
    table.put("b", 20)

    assert table.remove("a")
    assert not table.contains("a")
    assert table.size() == 1

def test_remove_nonexistent_key():
    table = HashTable()

    assert not table.remove("missing")

def test_collision_handling():
    table = HashTable(capacity=1)

    table.put("first", 100)
    table.put("second", 200)
    table.put("third", 300)

    assert table.get("first") == 100
    assert table.get("second") == 200
    assert table.get("third") == 300

    assert table.size() == 3

def test_keys():
    table = HashTable()

    table.put("a", 1)
    table.put("b", 2)

    assert set(table.keys()) == {"a", "b"}

def test_clear():
    table = HashTable()

    table.put("a", 1)
    table.put("b", 2)

    table.clear()

    assert table.size() == 0
    assert table.keys() == []

def test_invalid_capacity():
    with pytest.raises(ValueError):
        HashTable(capacity=0)