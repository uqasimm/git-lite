class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class Queue:
    def __init__(self):
        self.front = None
        self.rear = None
        self._size = 0

    def enqueue(self, data):
        new_node = Node(data)

        if self.empty():
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node

        self._size += 1

    def dequeue(self):
        if self.empty():
            raise IndexError("Queue is empty")

        removed_data = self.front.data

        self.front = self.front.next

        if self.front is None:
            self.rear = None

        self._size -= 1

        return removed_data

    def peek(self):
        if self.empty():
            return None

        return self.front.data

    def empty(self):
        return self.front is None

    def size(self):
        return self._size