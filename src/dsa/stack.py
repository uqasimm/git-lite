class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class Stack:
    def __init__(self):
        self.top = None
        self._size = 0

    def push(self, data):
        new_node = Node(data)

        new_node.next = self.top
        self.top = new_node

        self._size += 1

    def pop(self):
        if self.empty():
            raise IndexError("Stack is empty")

        removed_data = self.top.data

        self.top = self.top.next
        self._size -= 1

        return removed_data

    def peek(self):
        if self.empty():
            return None

        return self.top.data

    def empty(self):
        return self.top is None

    def size(self):
        return self._size