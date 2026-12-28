class TreeNode:
    def __init__(self, name, is_file=False):
        self.name = name
        self.is_file = is_file
        self.children = []

class Tree:
    def __init__(self, root_name="root"):
        self.root = TreeNode(root_name)

    def _find_child(self, parent, name):
        for child in parent.children:
            if child.name == name:
                return child

        return None

    def add_path(self, path, is_file=True):
        parts = path.replace("\\", "/").strip("/").split("/")

        current = self.root

        for i, part in enumerate(parts):

            child = self._find_child(current, part)

            if child is None:
                is_last = (i == len(parts) - 1)

                child = TreeNode(
                    part,
                    is_file=is_file and is_last
                )

                current.children.append(child)

            current = child

        return current

    def search(self, name):
        return self._search_recursive(self.root, name)

    def _search_recursive(self, node, name):
        if node.name == name:
            return node

        for child in node.children:
            result = self._search_recursive(child, name)

            if result is not None:
                return result

        return None

    def display(self):
        print(self.root.name + "/")
        self._display_recursive(self.root, "")

    def _display_recursive(self, node, prefix):
        for i, child in enumerate(node.children):

            is_last = (i == len(node.children) - 1)

            if is_last:
                connector = "└── "
                new_prefix = prefix + "    "
            else:
                connector = "├── "
                new_prefix = prefix + "│   "

            suffix = "/" if not child.is_file else ""

            print(prefix + connector + child.name + suffix)

            self._display_recursive(child, new_prefix)