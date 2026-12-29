"""
Algorithm 3: Rabin-Karp String Matching via Modular Rolling Hash.

Authors (VNU University of Science — VNU-HUS):
- Tran Quang Vu
- Nguyen Hai Loc
- Tran Manh Toan
- Kim Nguyen Thai Truong
"""

from typing import List, Tuple


def rabin_karp_search(
    text: str,
    pattern: str,
    base: int = 256,
    prime: int = 101,
) -> List[int]:
    """
    Find all starting indices where `pattern` appears in `text` using Rabin-Karp
    rolling hash:
        H_{i+1} = (d * (H_i - ord(T[i]) * h) + ord(T[i + m])) mod q

    Parameters
    ----------
    text : str
        Target string of length n.
    pattern : str
        Query pattern of length m.
    base : int, default=256
        Positional radix `d`.
    prime : int, default=101
        Prime modulus `q` for rolling hash compression.

    Time Complexity:
        - Expected / Average: O(n + m)
        - Worst case (hash collisions): O(n * m)
    Space Complexity: O(1) auxiliary space.
    """
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    h = pow(base, m - 1, prime)
    hash_p = 0
    hash_t = 0

    for idx in range(m):
        hash_p = (base * hash_p + ord(pattern[idx])) % prime
        hash_t = (base * hash_t + ord(text[idx])) % prime

    positions: List[int] = []
    for i in range(n - m + 1):
        if hash_p == hash_t:
            if text[i : i + m] == pattern:
                positions.append(i)
        if i < n - m:
            hash_t = (
                base * (hash_t - ord(text[i]) * h) + ord(text[i + m])
            ) % prime

    return positions


def search_in_messages(
    lines: List[str],
    keyword: str,
    base: int = 256,
    prime: int = 101,
) -> List[Tuple[int, str, List[int]]]:
    """
    Precompute pattern hash once, then scan chat log lines via Rolling Hash.
    """
    m = len(keyword)
    if m == 0:
        return []

    h = pow(base, m - 1, prime)
    hash_p = 0
    for ch in keyword:
        hash_p = (base * hash_p + ord(ch)) % prime

    results: List[Tuple[int, str, List[int]]] = []
    for idx, raw_line in enumerate(lines, start=1):
        line = raw_line.rstrip("\r\n")
        parts = line.split("|", 2)
        content = parts[2].strip() if len(parts) == 3 else line
        n = len(content)
        if m > n:
            continue

        hash_t = 0
        for k in range(m):
            hash_t = (base * hash_t + ord(content[k])) % prime

        hits: List[int] = []
        for i in range(n - m + 1):
            if hash_p == hash_t and content[i : i + m] == keyword:
                hits.append(i)
            if i < n - m:
                hash_t = (
                    base * (hash_t - ord(content[i]) * h) + ord(content[i + m])
                ) % prime

        if hits:
            results.append((idx, line, hits))

    return results
