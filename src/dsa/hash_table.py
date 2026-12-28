class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


class HashTable:
    def __init__(self, capacity=101):
        if capacity <= 0:
            raise ValueError("Capacity must be greater than zero")

        self.capacity = capacity
        self.size_count = 0

        self.buckets = [None] * capacity

    def _hash(self, key):
        h = 5381

        for char in key:
            h = h * 33 + ord(char)

        return h % self.capacity

    def put(self, key, value):
        index = self._hash(key)

        current = self.buckets[index]

        while current is not None:

            if current.key == key:
                current.value = value
                return

            current = current.next

        new_node = Node(key, value)
        new_node.next = self.buckets[index]
        self.buckets[index] = new_node

        self.size_count += 1

    def get(self, key):
        index = self._hash(key)

        current = self.buckets[index]

        while current is not None:

            if current.key == key:
                return current.value

            current = current.next

        return None

    def contains(self, key):
        index = self._hash(key)

        current = self.buckets[index]

        while current is not None:

            if current.key == key:
                return True

            current = current.next

        return False

    def remove(self, key):
        index = self._hash(key)

        current = self.buckets[index]
        previous = None

        while current is not None:

            if current.key == key:

                if previous is not None:
                    previous.next = current.next
                else:
                    self.buckets[index] = current.next

                self.size_count -= 1
                return True

            previous = current
            current = current.next

        return False

    def keys(self):
        result = []

        for bucket in self.buckets:
            current = bucket

            while current is not None:
                result.append(current.key)
                current = current.next

        return result

    def size(self):
        return self.size_count

    def clear(self):
        self.buckets = [None] * self.capacity
        self.size_count = 0