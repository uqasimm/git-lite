from src.dsa.stack import Stack

def test_push():
    stack = Stack()

    stack.push(10)
    stack.push(20)

    assert stack.size() == 2
    assert stack.peek() == 20

def test_pop():
    stack = Stack()

    stack.push(10)
    stack.push(20)

    assert stack.pop() == 20
    assert stack.pop() == 10
    assert stack.empty()

def test_peek():
    stack = Stack()

    stack.push(100)

    assert stack.peek() == 100
    assert stack.size() == 1

def test_pop_empty_stack():
    stack = Stack()

    try:
        stack.pop()
        assert False, "Expected IndexError"
    except IndexError:
        pass