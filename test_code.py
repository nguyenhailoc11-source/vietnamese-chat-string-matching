"""
Single-file interactive test runner for Chat Message String Matching.
Highlights matched keywords in the terminal and prints execution timing.
"""

import argparse
import time
from typing import List, Tuple

import Brute_Force
import Boyer_Moore
import Rabin_Karp
from Suffix_Tree import GeneralizedSuffixTree

ANSI_HIGHLIGHT = "\033[1;33m"
ANSI_RESET = "\033[0m"


def highlight_keyword(text: str, keyword: str) -> str:
    """Wrap all occurrences of `keyword` in `text` with ANSI bold yellow."""
    if not keyword:
        return text
    return text.replace(keyword, f"{ANSI_HIGHLIGHT}{keyword}{ANSI_RESET}")


def run_single_test(
    file_path: str,
    keyword: str,
    algorithm: str,
    max_display: int = 15,
) -> Tuple[List[Tuple[int, str, List[int]]], float]:
    """Execute a single string-matching algorithm on `file_path` and print summary."""
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    print("=" * 72)
    print(f"File       : {file_path} ({len(lines):,} lines)")
    print(f"Keyword    : '{keyword}' (length = {len(keyword)})")
    print(f"Algorithm  : {algorithm}")
    print("=" * 72)

    if algorithm == "Brute_Force":
        t0 = time.perf_counter()
        matches = Brute_Force.search_in_messages(lines, keyword)
        elapsed = time.perf_counter() - t0
    elif algorithm == "Boyer_Moore":
        t0 = time.perf_counter()
        matches = Boyer_Moore.search_in_messages(lines, keyword)
        elapsed = time.perf_counter() - t0
    elif algorithm == "Rabin_Karp":
        t0 = time.perf_counter()
        matches = Rabin_Karp.search_in_messages(lines, keyword)
        elapsed = time.perf_counter() - t0
    elif algorithm == "Suffix_Tree":
        t_build0 = time.perf_counter()
        index = GeneralizedSuffixTree.from_messages(lines)
        build_time = time.perf_counter() - t_build0

        t_query0 = time.perf_counter()
        matches = index.search_messages(keyword)
        elapsed = time.perf_counter() - t_query0
        print(f"[Suffix Tree] Index Build Time : {build_time:.6f} s")
    else:
        raise ValueError(
            f"Unknown algorithm '{algorithm}'. Choose from: "
            "Brute_Force, Boyer_Moore, Rabin_Karp, Suffix_Tree"
        )

    for line_no, raw_line, _ in matches[:max_display]:
        print(f"[Line {line_no:>5}] {highlight_keyword(raw_line, keyword)}")

    if len(matches) > max_display:
        print(f"... and {len(matches) - max_display:,} additional matching messages.")

    print("-" * 72)
    print(f"Total Matching Messages : {len(matches):,}")
    print(f"Search Execution Time   : {elapsed:.6f} seconds ({elapsed * 1000:.3f} ms)")
    print("=" * 72)
    return matches, elapsed


if __name__ == "__main__":
    # Default configuration (can be edited directly or overridden via CLI flags)
    duong_dan_file = "data_daily/354.txt"
    tu_khoa = "họp nhóm"

    # Uncomment desired algorithm:
    # THUAT_TOAN_CAN_DUNG = "Brute_Force"
    THUAT_TOAN_CAN_DUNG = "Boyer_Moore"
    # THUAT_TOAN_CAN_DUNG = "Rabin_Karp"
    # THUAT_TOAN_CAN_DUNG = "Suffix_Tree"

    parser = argparse.ArgumentParser(description="Test string matching on a chat log file.")
    parser.add_argument("--file", default=duong_dan_file, help="Path to input .txt chat dataset")
    parser.add_argument("--keyword", default=tu_khoa, help="Keyword / pattern to search")
    parser.add_argument(
        "--algo",
        default=THUAT_TOAN_CAN_DUNG,
        choices=["Brute_Force", "Boyer_Moore", "Rabin_Karp", "Suffix_Tree"],
        help="String matching algorithm to run",
    )
    args = parser.parse_args()

    run_single_test(args.file, args.keyword, args.algo)
