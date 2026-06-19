from trie import Trie


class Homework(Trie):
    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError("pattern must be a string")
        if not pattern:
            raise ValueError("pattern must not be empty")

        count = 0
        for word in self.all_words():
            if word.endswith(pattern):
                count += 1
        return count

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError("prefix must be a string")
        if not prefix:
            raise ValueError("prefix must not be empty")

        node = self._root
        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]
        return True


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    assert trie.count_words_with_suffix("e") == 1      # apple
    assert trie.count_words_with_suffix("ion") == 1    # application
    assert trie.count_words_with_suffix("a") == 1      # banana
    assert trie.count_words_with_suffix("at") == 1     # cat

    assert trie.has_prefix("app") == True   # apple, application
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True   # banana
    assert trie.has_prefix("ca") == True    # cat

    print("All assertions passed.")
