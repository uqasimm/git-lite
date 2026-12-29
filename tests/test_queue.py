import pytest
from src.dsa.queue import Queue

def test_enqueue():
    queue = Queue()

    queue.enqueue(10)
    queue.enqueue(20)

    assert queue.size() == 2
    assert queue.peek() == 10

def test_dequeue():
    queue = Queue()

    queue.enqueue(10)
    queue.enqueue(20)
    queue.enqueue(30)

    assert queue.dequeue() == 10
    assert queue.dequeue() == 20
    assert queue.dequeue() == 30

    assert queue.empty()

def test_peek():
    queue = Queue()

    queue.enqueue(100)

    assert queue.peek() == 100
    assert queue.size() == 1

def test_empty_queue():
    queue = Queue()

    assert queue.empty()
    assert queue.size() == 0
    assert queue.peek() is None

def test_dequeue_empty_queue():
    queue = Queue()

    with pytest.raises(IndexError):
        queue.dequeue()

def test_enqueue_after_emptying():
    queue = Queue()

    queue.enqueue(10)
    queue.dequeue()

    queue.enqueue(20)

    assert queue.peek() == 20
    assert queue.dequeue() == 20
    assert queue.empty()