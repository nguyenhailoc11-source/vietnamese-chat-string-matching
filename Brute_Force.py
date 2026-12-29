"""
Algorithm 1: Brute Force String Matching for Chat Message Search.

Authors (VNU University of Science — VNU-HUS):
- Tran Quang Vu
- Nguyen Hai Loc
- Tran Manh Toan
- Kim Nguyen Thai Truong
"""

from typing import List, Tuple


def brute_force_search(text: str, pattern: str) -> List[int]:
    """
    Find all starting indices where `pattern` appears in `text` (0-indexed).

    Time Complexity:
        - Worst case: O((n - m + 1) * m) = O(n * m)
        - Best / Typical natural text case: O(n)
    Space Complexity: O(1) auxiliary space.
    """
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    positions: List[int] = []
    for i in range(n - m + 1):
        match = True
        for j in range(m):
            if text[i + j] != pattern[j]:
                match = False
                break
        if match:
            positions.append(i)
    return positions


def search_in_messages(lines: List[str], keyword: str) -> List[Tuple[int, str, List[int]]]:
    """
    Scan chat log lines formatted as `Timestamp | Sender | Message`
    and return matching (line_number, raw_line, match_positions_in_content).
    """
    results: List[Tuple[int, str, List[int]]] = []
    for idx, raw_line in enumerate(lines, start=1):
        line = raw_line.rstrip("\r\n")
        parts = line.split("|", 2)
        content = parts[2].strip() if len(parts) == 3 else line
        hits = brute_force_search(content, keyword)
        if hits:
            results.append((idx, line, hits))
    return results
