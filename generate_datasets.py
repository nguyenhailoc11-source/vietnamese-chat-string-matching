"""
Deterministic generator for the 3 simulated chat datasets:
- data_daily/ (354.txt, 15000.txt)   — Everyday Vietnamese conversations
- data_noisy/ (372.txt, 20000.txt)   — Emoji-heavy, noisy Unicode & chat slang
- data_spam/  (25.txt, 16225.txt)    — Repetitive promotional spam templates

Each line follows the pipe-delimited format:
    Timestamp | Sender | Message_Content
"""

import os
import random
from typing import List


SENDERS_DAILY = [
    "Minh Anh", "Hải Lộc", "Quang Vũ", "Mạnh Toàn", "Thái Trường", "Lan Hương", "Đức Huy"
]

TEMPLATES_DAILY = [
    "Hôm nay nhóm mình họp nhóm lúc 8 giờ tối trên Google Meet nhé mọi người.",
    "Mình vừa đẩy bản nháp báo cáo phân tích thiết kế thuật toán lên thư mục chung rồi.",
    "Chiều nay đi học trên giảng đường T5 nhớ mang theo máy tính để chạy thực nghiệm nhé.",
    "Cậu kiểm tra lại phần bảng đánh giá độ phức tạp thời gian và bộ nhớ giúp mình với.",
    "hahaha hahaha câu này hôm qua thầy vừa hỏi trên lớp luôn đó.",
    "Tài liệu ôn tập môn cấu trúc dữ liệu và giải thuật mình đã tổng hợp xong rồi nha.",
    "Sáng mai đi thư viện sớm không các cậu ơi, tầm 7h30 có mặt nhé.",
    "Kết quả chạy thử trên tập dữ liệu lớn khá ổn định và khớp với lý thuyết.",
]

TEMPLATES_NOISY = [
    "Trời ơi deadline 😭 dí sát nút rồi các ông ơi cứu tui với 🔥🔥🔥",
    "ok chốt kèo nha bro 👍👍👍 tối gặp ở quán cũ nhé 😎✨",
    "tối nay code xuyên màn đêm luôn 🔥🔥 quyết tâm xong phần benchmark 💻🚀",
    "😂😂😂 😂😂😂 cười xỉu với quả bug tràn bộ nhớ hôm qua luôn á 🤣💀",
    "Ủa sao chạy test case này nó ra kết quả lạ vậy ta 🤔❓ @all check hộ với 🙏",
    "Đỉnh nóc kịch trần bay phấp phới luôn 🎉🥳 chúc mừng nhóm hoàn thành báo cáo 💯✨",
    "Mạng lag quá huhu 😭📡 gửi file mãi không lên được ⏳💦",
    "kkk chuẩn bài rồi đấy bro ơi ⚡🔥 cứ thế mà triển thôi 🚀",
]

TEMPLATES_SPAM = [
    "[THONG BAO] KHUYEN MAI cuc soc cuoi tuan! Mua 1 tang 1 toan bo san pham tai cua hang.",
    "[QC] Chuong trinh KM dac biet danh rieng cho khach hang VIP ma so #{code} ngay hom nay!",
    "HOT HOT! NHAN NGAY VOUCHER GIAM GIA 50 PHAN TRAM khi dang ky tai link https://promo.example/{code}",
    "SALE SALE SALE sập sàn duy nhất khung giờ vàng 12h-14h, số lượng có hạn truy cập ngay!",
    "Chuc mung thue bao 09{phone} da trung thuong phieu mua hang tri gia 5.000.000 VND.",
    "FLASH DEAL KHUYEN MAI {pct}% cho don hang dau tien, nhap ma KM{code} truoc 23:59!",
]


def _format_timestamp(idx: int) -> str:
    day = 1 + (idx // 1440) % 28
    hour = (8 + (idx // 60)) % 24
    minute = idx % 60
    second = (idx * 17) % 60
    return f"2025-11-{day:02d} {hour:02d}:{minute:02d}:{second:02d}"


def generate_lines(mode: str, count: int, seed: int = 42) -> List[str]:
    rng = random.Random(seed + count)
    lines: List[str] = []
    for i in range(count):
        ts = _format_timestamp(i)
        if mode == "daily":
            sender = rng.choice(SENDERS_DAILY)
            msg = rng.choice(TEMPLATES_DAILY)
        elif mode == "noisy":
            sender = rng.choice(SENDERS_DAILY)
            msg = rng.choice(TEMPLATES_NOISY)
        elif mode == "spam":
            sender = f"PromoBot_{(i % 5) + 1}"
            tpl = rng.choice(TEMPLATES_SPAM)
            msg = tpl.format(
                code=f"{rng.randint(1000, 9999)}",
                phone=f"{rng.randint(10000000, 99999999)}",
                pct=rng.choice([30, 40, 50, 70]),
            )
        else:
            raise ValueError(f"Unsupported mode: {mode}")
        lines.append(f"{ts} | {sender} | {msg}\n")
    return lines


def build_all_datasets(base_dir: str = ".") -> None:
    specs = {
        "data_daily": ("daily", [354, 15000]),
        "data_noisy": ("noisy", [372, 20000]),
        "data_spam": ("spam", [25, 16225]),
    }
    for folder, (mode, sizes) in specs.items():
        out_folder = os.path.join(base_dir, folder)
        os.makedirs(out_folder, exist_ok=True)
        for n in sizes:
            fpath = os.path.join(out_folder, f"{n}.txt")
            lines = generate_lines(mode, n)
            with open(fpath, "w", encoding="utf-8") as f:
                f.writelines(lines)
            print(f"Generated {fpath} ({n:,} lines)")


if __name__ == "__main__":
    build_all_datasets()
