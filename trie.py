class _Node:
    def __init__(self):
        self.children = {}
        self.value = None
        self.is_end = False


class Trie:
    def __init__(self):
        self._root = _Node()

    def put(self, key: str, value) -> None:
        node = self._root
        for char in key:
            if char not in node.children:
                node.children[char] = _Node()
            node = node.children[char]
        node.is_end = True
        node.value = value

    def get(self, key: str):
        node = self._root
        for char in key:
            if char not in node.children:
                return None
            node = node.children[char]
        return node.value if node.is_end else None

    def _collect_words(self, node: _Node, prefix: str, results: list) -> None:
        if node.is_end:
            results.append(prefix)
        for char, child in node.children.items():
            self._collect_words(child, prefix + char, results)

    def all_words(self) -> list:
        results = []
        self._collect_words(self._root, "", results)
        return results
