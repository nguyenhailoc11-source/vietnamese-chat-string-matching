"""
Unit & Parity Tests for the 4 String Matching Algorithms.
Verifies exact index parity across Vietnamese diacritics, Emoji/Unicode,
repetitive overlapping patterns, boundary conditions, and chat message logs.
"""

import pytest

from Brute_Force import brute_force_search, search_in_messages as bf_messages
from Boyer_Moore import boyer_moore_search, search_in_messages as bm_messages
from Rabin_Karp import rabin_karp_search, search_in_messages as rk_messages
from Suffix_Tree import GeneralizedSuffixTree, suffix_tree_search


ALGORITHMS = [
    brute_force_search,
    boyer_moore_search,
    rabin_karp_search,
    suffix_tree_search,
]


@pytest.mark.parametrize(
    "text,pattern,expected",
    [
        # Classic report example (Chapter 1 & 2)
        ("Hom nay troi dep va hom nay toi di hoc", "hom nay", [20]),
        ("hom nay troi dep va hom nay toi di hoc", "hom nay", [0, 20]),
        # Suffix Tree report example (Chapter 5: "hi_hi")
        ("hi_hi", "hi", [0, 3]),
        # Overlapping & repetitive patterns
        ("AAAAA", "AAA", [0, 1, 2]),
        ("ABABABAB", "ABAB", [0, 2, 4]),
        ("SALE SALE SALE", "SALE SALE", [0, 5]),
        # Good Suffix tricky border cases
        ("XBBAA", "BAA", [2]),
        ("CABABCABAB", "CABAB", [0, 5]),
        ("ABBABBAB", "ABBAB", [0, 3]),
        # Vietnamese Unicode diacritics
        (
            "Hôm nay nhóm mình họp nhóm báo cáo thuật toán khớp xâu.",
            "họp nhóm",
            [18],
        ),
        # Noisy Unicode & Emojis
        ("deadline 😭 dí quá rồi 😭🔥 deadline 😭 ơi", "deadline 😭", [0, 25]),
        ("😂😂😂 😂😂😂", "😂😂", [0, 1, 4, 5]),
        # Boundary & empty / not found cases
        (" ngắn ", "chuỗi dài hơn văn bản rất nhiều", []),
        ("khong co tu khoa nay", "xyz123", []),
        ("exact_match", "exact_match", [0]),
        ("a", "a", [0]),
        ("abc", "", []),
    ],
)
def test_exact_position_parity(text: str, pattern: str, expected: list) -> None:
    for algo_fn in ALGORITHMS:
        assert algo_fn(text, pattern) == expected, f"Failed in {algo_fn.__name__}"


def test_chat_message_pipeline_parity() -> None:
    sample_logs = [
        "2025-11-01 08:00:00 | Hải Lộc | Hôm nay họp nhóm phân tích thuật toán nhé.\n",
        "2025-11-01 08:02:15 | Quang Vũ | Ok tối nay 8h họp nhóm trên Meet nha 🔥\n",
        "2025-11-01 08:05:40 | Mạnh Toàn | Đã cập nhật biểu đồ benchmark mới nhất.\n",
        "2025-11-01 08:07:12 | Thái Trường | Nhớ kiểm tra kịch bản họp nhóm và họp nhóm bù.\n",
    ]
    keyword = "họp nhóm"

    r_bf = bf_messages(sample_logs, keyword)
    r_bm = bm_messages(sample_logs, keyword)
    r_rk = rk_messages(sample_logs, keyword)
    r_st = GeneralizedSuffixTree.from_messages(sample_logs).search_messages(keyword)

    assert len(r_bf) == 3
    assert r_bf == r_bm == r_rk == r_st
    # Line 4 contains two occurrences of "họp nhóm"
    assert len(r_bf[2][2]) == 2
