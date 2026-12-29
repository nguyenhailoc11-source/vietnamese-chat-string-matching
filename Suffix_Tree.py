"""
Algorithm 4: Suffix Tree / Generalized Suffix Trie for Static Chat Indexing.

Supports both:
1. Single-string compressed Suffix Tree pattern matching (`SuffixTree`, Algorithm 4).
2. Generalized Suffix Trie / Compressed Tree over multi-line chat archives
   (`GeneralizedSuffixTree`) enabling sub-2ms keyword lookup after indexing.

Authors (VNU University of Science — VNU-HUS):
- Tran Quang Vu
- Nguyen Hai Loc
- Tran Manh Toan
- Kim Nguyen Thai Truong
"""

from typing import Dict, List, Optional, Tuple


class _Edge:
    """Compressed Suffix Tree edge storing a label slice and target node."""

    __slots__ = ("label", "target")

    def __init__(self, label: str, target: "_Node") -> None:
        self.label = label
        self.target = target


class _Node:
    """Node in a Compressed Suffix Tree."""

    __slots__ = ("edges", "occurrences")

    def __init__(self) -> None:
        self.edges: Dict[str, _Edge] = {}
        self.occurrences: List[Tuple[int, int]] = []


class GeneralizedSuffixTree:
    """
    Compressed Generalized Suffix Tree indexing one or multiple chat messages.

    - Edge labels are compressed substrings (path compression), keeping node count O(N).
    - Leaf / subtree occurrences store `(doc_id, char_offset)` pairs.
    """

    def __init__(self) -> None:
        self.root = _Node()
        self.lines: List[str] = []

    def insert_document(self, doc_id: int, text: str) -> None:
        """Insert all suffixes of `text` into the compressed suffix tree."""
        n = len(text)
        for start in range(n):
            self._insert_suffix(text, start, doc_id)

    def _insert_suffix(self, text: str, suffix_start: int, doc_id: int) -> None:
        curr = self.root
        i = suffix_start
        n = len(text)

        while i < n:
            ch = text[i]
            edge = curr.edges.get(ch)
            if edge is None:
                leaf = _Node()
                leaf.occurrences.append((doc_id, suffix_start))
                curr.edges[ch] = _Edge(text[i:], leaf)
                return

            label = edge.label
            label_len = len(label)
            # Find longest common prefix between text[i:] and edge.label
            k = 0
            while k < label_len and i + k < n and text[i + k] == label[k]:
                k += 1

            if k == label_len:
                curr = edge.target
                i += k
            else:
                # Split existing edge at position k
                mid = _Node()
                old_child = edge.target
                mid.edges[label[k]] = _Edge(label[k:], old_child)

                edge.label = label[:k]
                edge.target = mid

                if i + k < n:
                    leaf = _Node()
                    leaf.occurrences.append((doc_id, suffix_start))
                    mid.edges[text[i + k]] = _Edge(text[i + k :], leaf)
                else:
                    mid.occurrences.append((doc_id, suffix_start))
                return

        curr.occurrences.append((doc_id, suffix_start))

    @classmethod
    def from_messages(cls, lines: List[str]) -> "GeneralizedSuffixTree":
        """Build a Generalized Suffix Tree over a list of chat log lines."""
        tree = cls()
        tree.lines = [ln.rstrip("\r\n") for ln in lines]
        for idx, line in enumerate(tree.lines):
            parts = line.split("|", 2)
            content = parts[2].strip() if len(parts) == 3 else line
            tree.insert_document(idx, content)
        return tree

    def _match_node(self, pattern: str) -> Optional[_Node]:
        """
        Traverse compressed edges matching `pattern` in O(m) character comparisons
        (Algorithm 4: SuffixTreeSearch).
        """
        if not pattern:
            return None

        curr = self.root
        i = 0
        m = len(pattern)

        while i < m:
            edge = curr.edges.get(pattern[i])
            if edge is None:
                return None
            label = edge.label
            j = 0
            label_len = len(label)
            while j < label_len and i < m:
                if label[j] != pattern[i]:
                    return None
                i += 1
                j += 1
            curr = edge.target

        return curr

    def exists(self, pattern: str) -> bool:
        """Return True if `pattern` occurs anywhere in the indexed text (O(m))."""
        return self._match_node(pattern) is not None

    def search_occurrences(self, pattern: str) -> List[Tuple[int, int]]:
        """Return all `(doc_id, char_offset)` pairs matching `pattern`."""
        node = self._match_node(pattern)
        if node is None:
            return []

        results: List[Tuple[int, int]] = []
        stack = [node]
        while stack:
            curr = stack.pop()
            results.extend(curr.occurrences)
            for edge in curr.edges.values():
                stack.append(edge.target)
        return results

    def search_messages(self, keyword: str) -> List[Tuple[int, str, List[int]]]:
        """Query the pre-built index and return grouped chat message matches."""
        raw_hits = self.search_occurrences(keyword)
        if not raw_hits:
            return []

        grouped: Dict[int, List[int]] = {}
        for doc_id, pos in raw_hits:
            grouped.setdefault(doc_id, []).append(pos)

        output: List[Tuple[int, str, List[int]]] = []
        for doc_id in sorted(grouped.keys()):
            output.append((doc_id + 1, self.lines[doc_id], sorted(grouped[doc_id])))
        return output


def suffix_tree_search(text: str, pattern: str) -> List[int]:
    """Convenience single-string search building a Suffix Tree over `text`."""
    if not pattern or len(pattern) > len(text):
        return []
    tree = GeneralizedSuffixTree()
    tree.insert_document(0, text)
    return sorted(pos for _, pos in tree.search_occurrences(pattern))
