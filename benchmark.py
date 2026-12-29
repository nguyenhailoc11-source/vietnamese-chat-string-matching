"""
Automated Performance Benchmark across 3 Chat Datasets and 5 Query Scenarios.

Compares:
1. Brute Force (100% actual scan)
2. Boyer-Moore (100% actual scan)
3. Rabin-Karp (100% actual scan)
4. Suffix Tree — Total (Estimated Build + Lookup via LIMIT_LINES_SF sampling)
5. Suffix Tree — Query Only (Pre-indexed O(m) lookup)

Outputs formatted console timing tables and logarithmic Matplotlib charts in `benchmark_charts/`.
"""

import argparse
import os
import time
from typing import Dict, List

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import Brute_Force
import Boyer_Moore
import Rabin_Karp
from Suffix_Tree import GeneralizedSuffixTree


DATA_FOLDERS = ["data_daily", "data_noisy", "data_spam"]

# 5 real-world query scenarios per dataset
SCENARIOS: Dict[str, Dict[str, str]] = {
    "data_daily": {
        "NORMAL": "họp nhóm",
        "SHORT_WORD": "đi",
        "LONG_WORD": "báo cáo phân tích thiết kế thuật toán",
        "NOT_FOUND": "chuỗi_không_hề_xuất_hiện_xyz99",
        "REPETITIVE": "hahaha hahaha",
    },
    "data_noisy": {
        "NORMAL": "deadline 😭",
        "SHORT_WORD": "ok",
        "LONG_WORD": "tối nay code xuyên màn đêm luôn 🔥🔥",
        "NOT_FOUND": "không_tồn_tại_trong_chat_🚀999",
        "REPETITIVE": "😂😂😂 😂😂😂",
    },
    "data_spam": {
        "NORMAL": "KHUYEN MAI",
        "SHORT_WORD": "KM",
        "LONG_WORD": "NHAN NGAY VOUCHER GIAM GIA 50 PHAN TRAM",
        "NOT_FOUND": "MA_CODE_KHONG_TON_TAI_0000",
        "REPETITIVE": "SALE SALE SALE",
    },
}

# Sample line cap for Suffix Tree construction to avoid RAM exhaustion on huge logs
LIMIT_LINES_SF = 50


def list_dataset_files(folder: str) -> List[str]:
    """Return `.txt` files inside `folder` sorted by line-count filename."""
    if not os.path.isdir(folder):
        return []
    files = [f for f in os.listdir(folder) if f.endswith(".txt")]

    def sort_key(name: str) -> int:
        stem = os.path.splitext(name)[0]
        return int(stem) if stem.isdigit() else 0

    return [os.path.join(folder, f) for f in sorted(files, key=sort_key)]


def run_benchmarks(limit_lines_sf: int = LIMIT_LINES_SF, chart_dir: str = "benchmark_charts") -> None:
    os.makedirs(chart_dir, exist_ok=True)

    for folder in DATA_FOLDERS:
        files = list_dataset_files(folder)
        if not files:
            print(f"[WARN] Skipping missing or empty folder: {folder}")
            continue

        scenarios = SCENARIOS[folder]
        for scenario_name, keyword in scenarios.items():
            line_counts: List[int] = []
            bf_times: List[float] = []
            bm_times: List[float] = []
            rk_times: List[float] = []
            st_total_times: List[float] = []
            st_query_times: List[float] = []

            print("\n" + "=" * 86)
            print(f"DATASET: {folder.upper()} | SCENARIO: {scenario_name} | KEYWORD: '{keyword}'")
            print("=" * 86)
            print(
                f"{'Lines':>8} | {'Brute Force':>12} | {'Boyer-Moore':>12} | "
                f"{'Rabin-Karp':>12} | {'ST (Build+Q)':>13} | {'ST (Query)':>12}"
            )
            print("-" * 86)

            for fpath in files:
                with open(fpath, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                n_lines = len(lines)
                line_counts.append(n_lines)

                # 1. Brute Force
                t0 = time.perf_counter()
                bf_hits = Brute_Force.search_in_messages(lines, keyword)
                t_bf = max(time.perf_counter() - t0, 1e-6)

                # 2. Boyer-Moore
                t0 = time.perf_counter()
                bm_hits = Boyer_Moore.search_in_messages(lines, keyword)
                t_bm = max(time.perf_counter() - t0, 1e-6)

                # 3. Rabin-Karp
                t0 = time.perf_counter()
                rk_hits = Rabin_Karp.search_in_messages(lines, keyword)
                t_rk = max(time.perf_counter() - t0, 1e-6)

                assert len(bf_hits) == len(bm_hits) == len(rk_hits), (
                    f"Result mismatch on {fpath} ({scenario_name})"
                )

                # 4 & 5. Suffix Tree (sampled build + exact query timing)
                sample_n = min(n_lines, limit_lines_sf)
                sample_lines = lines[:sample_n]
                t0 = time.perf_counter()
                st_index = GeneralizedSuffixTree.from_messages(sample_lines)
                t_build_sample = time.perf_counter() - t0

                scale_factor = n_lines / max(sample_n, 1)
                t_build_est = t_build_sample * scale_factor

                t0 = time.perf_counter()
                _ = st_index.search_messages(keyword)
                t_query = max(time.perf_counter() - t0, 1e-6)
                t_total = t_build_est + t_query

                bf_times.append(t_bf)
                bm_times.append(t_bm)
                rk_times.append(t_rk)
                st_total_times.append(t_total)
                st_query_times.append(t_query)

                print(
                    f"{n_lines:>8,} | {t_bf:>11.6f}s | {t_bm:>11.6f}s | "
                    f"{t_rk:>11.6f}s | {t_total:>12.6f}s | {t_query:>11.6f}s"
                )

            # Export log-scale performance chart
            x_labels = [str(c) for c in line_counts]
            x_pos = np.arange(len(line_counts))

            plt.figure(figsize=(10, 5.5))
            plt.yscale("log")
            plt.plot(x_pos, bf_times, "o-", color="#dc2626", label="1. Brute Force (100% actual)")
            plt.plot(x_pos, bm_times, "s-", color="#16a34a", label="2. Boyer-Moore (100% actual)")
            plt.plot(x_pos, rk_times, "^-", color="#eab308", label="3. Rabin-Karp (100% actual)")
            plt.plot(
                x_pos,
                st_total_times,
                "d--",
                color="#7c3aed",
                label="4. Suffix Tree (Total: Build + Query)",
            )
            plt.plot(
                x_pos,
                st_query_times,
                "x:",
                color="#0284c7",
                label="5. Suffix Tree (Query Only)",
            )

            plt.xticks(x_pos, x_labels)
            plt.xlabel("Dataset Size (Number of Chat Lines)")
            plt.ylabel("Execution Time (Seconds — Log Scale)")
            plt.title(
                f"String Matching Performance Benchmark (Log Scale)\n"
                f"Dataset: {folder.upper()} | Scenario: {scenario_name}"
            )
            plt.grid(True, which="both", linestyle="--", alpha=0.4)
            plt.legend(loc="best", fontsize=9)
            plt.tight_layout()

            out_png = os.path.join(chart_dir, f"{folder}_{scenario_name}.png")
            plt.savefig(out_png, dpi=150)
            plt.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run 4-algorithm string matching benchmark.")
    parser.add_argument(
        "--limit-sf",
        type=int,
        default=LIMIT_LINES_SF,
        help="Max sample lines for Suffix Tree construction (default: 50).",
    )
    parser.add_argument(
        "--out-dir",
        default="benchmark_charts",
        help="Output folder for logarithmic PNG charts.",
    )
    args = parser.parse_args()
    run_benchmarks(limit_lines_sf=args.limit_sf, chart_dir=args.out_dir)
