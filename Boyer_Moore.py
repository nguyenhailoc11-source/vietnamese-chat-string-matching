"""
Algorithm 2: Boyer-Moore String Matching (Bad Character + Good Suffix Heuristics).

Authors (VNU University of Science — VNU-HUS):
- Tran Quang Vu
- Nguyen Hai Loc
- Tran Manh Toan
- Kim Nguyen Thai Truong
"""

from typing import Dict, List, Tuple


def preprocess_bad_character(pattern: str) -> Dict[str, int]:
    """
    Build the Bad Character lookup table mapping each character in `pattern`
    to its rightmost index. Characters absent from `pattern` default to -1.
    Supports full Unicode (Vietnamese diacritics, emojis, special symbols).
    """
    bc: Dict[str, int] = {}
    for idx, ch in enumerate(pattern):
        bc[ch] = idx
    return bc


def preprocess_good_suffix(pattern: str) -> List[int]:
    """
    Build the Good Suffix shift table `gs` of length `m` in O(m) time:
      - For mismatch at index `j` (0 <= j < m), shift by `gs[j]`.
      - For a full match (`j < 0`), shift by `gs[0]` (pattern period).

    Internally computes standard strong Good Suffix shifts `shift[0..m]`
    where `shift[0]` is the full-match shift and `shift[j + 1]` is the
    mismatch shift at pattern index `j`.
    """
    m = len(pattern)
    if m == 0:
        return []

    shift = [0] * (m + 1)
    bpos = [0] * (m + 1)

    # Case 1: Matching suffix occurs elsewhere in pattern preceded by a different char
    i = m
    j = m + 1
    bpos[i] = j
    while i > 0:
        while j <= m and pattern[i - 1] != pattern[j - 1]:
            if shift[j] == 0:
                shift[j] = j - i
            j = bpos[j]
        i -= 1
        j -= 1
        bpos[i] = j

    # Case 2 & Case 3: Prefix of pattern matches a suffix of the matched good suffix
    j = bpos[0]
    for i in range(m + 1):
        if shift[i] == 0:
            shift[i] = j
        if i == j:
            j = bpos[j]

    # Map shift[1..m] -> gs[0..m-1]; note shift[0] == shift[1] mathematically for all patterns
    gs = [shift[idx + 1] for idx in range(m)]
    gs[0] = shift[0]
    return gs


def boyer_moore_search(text: str, pattern: str) -> List[int]:
    """
    Find all starting indices where `pattern` appears in `text` using Boyer-Moore.

    Time Complexity:
        - Preprocessing: O(m + |Sigma|)
        - Best case: O(n / m)
        - Worst case (all occurrences): O(n * m)
    Space Complexity: O(m + |Sigma|)
    """
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    bc = preprocess_bad_character(pattern)
    gs = preprocess_good_suffix(pattern)
    # Keep full mismatch shift for j=0 separately in case shift[0] == shift[1]
    positions: List[int] = []

    s = 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            positions.append(s)
            s += gs[0]
        else:
            bc_shift = j - bc.get(text[s + j], -1)
            gs_shift = gs[j]
            s += max(1, bc_shift, gs_shift)

    return positions


def search_in_messages(lines: List[str], keyword: str) -> List[Tuple[int, str, List[int]]]:
    """
    Preprocess `keyword` once, then scan all chat log lines using Boyer-Moore.
    """
    m = len(keyword)
    if m == 0:
        return []

    bc = preprocess_bad_character(keyword)
    gs = preprocess_good_suffix(keyword)
    results: List[Tuple[int, str, List[int]]] = []

    for idx, raw_line in enumerate(lines, start=1):
        line = raw_line.rstrip("\r\n")
        parts = line.split("|", 2)
        content = parts[2].strip() if len(parts) == 3 else line
        n = len(content)
        if m > n:
            continue

        hits: List[int] = []
        s = 0
        while s <= n - m:
            j = m - 1
            while j >= 0 and keyword[j] == content[s + j]:
                j -= 1
            if j < 0:
                hits.append(s)
                s += gs[0]
            else:
                s += max(1, j - bc.get(content[s + j], -1), gs[j])

        if hits:
            results.append((idx, line, hits))

    return results
