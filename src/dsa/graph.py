class Graph:
    def __init__(self):
        self.vertices = []

        self.adjacency_list = []

    def _find_vertex(self, vertex):
        if vertex in self.vertices:
            return self.vertices.index(vertex)

        return -1

    def add_vertex(self, vertex):
        if self._find_vertex(vertex) == -1:
            self.vertices.append(vertex)
            self.adjacency_list.append([])

    def add_edge(self, source, destination):
        self.add_vertex(source)
        self.add_vertex(destination)

        source_index = self._find_vertex(source)
        destination_index = self._find_vertex(destination)

        if destination_index not in self.adjacency_list[source_index]:
            self.adjacency_list[source_index].append(destination_index)

    def display_graph(self):
        for i in range(len(self.vertices)):
            connections = []

            for index in self.adjacency_list[i]:
                connections.append(self.vertices[index])

            print(self.vertices[i], "->", connections)

    def dfs(self, start):
        start_index = self._find_vertex(start)

        if start_index == -1:
            return []

        visited = []
        self._dfs_helper(start_index, visited)

        return visited

    def _dfs_helper(self, current, visited):
        visited.append(self.vertices[current])

        for neighbor in self.adjacency_list[current]:
            if self.vertices[neighbor] not in visited:
                self._dfs_helper(neighbor, visited)

    def bfs(self, start):
        start_index = self._find_vertex(start)

        if start_index == -1:
            return []

        visited = []
        queue = [start_index]
        visited_indices = [start_index]

        front = 0

        while front < len(queue):
            current = queue[front]
            front += 1

            visited.append(self.vertices[current])

            for neighbor in self.adjacency_list[current]:
                if neighbor not in visited_indices:
                    visited_indices.append(neighbor)
                    queue.append(neighbor)

        return visited