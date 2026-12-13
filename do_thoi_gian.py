"""Đo move_all_to_backup bằng timeit. Chạy cùng tệp này trước và sau khi sửa."""

import sys
from statistics import median
from timeit import Timer

from ai_phong_thi import move_all_to_backup
from phong_thi import ExamRoom

# Console Windows có thể mặc định cp1252; ép UTF-8 để in được tiêu đề tiếng Việt.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def make_room(n):
    room = ExamRoom(capacity=2)
    # Lặp mã sau 10.000 lượt để mỗi mã vẫn có đúng 4 chữ số.
    room.waiting.extend(f"HV{i % 10000:04d}" for i in range(n))
    return room


def measure_ms(n):
    # Mỗi lần chuyển sẽ làm rỗng hàng. Tạo lại hàng ngoài khoảng đo.
    timer = Timer(
        stmt="move_all_to_backup(room)",
        setup="room = make_room(n)",
        globals={
            "make_room": make_room,
            "move_all_to_backup": move_all_to_backup,
            "n": n,
        },
    )
    return median(timer.repeat(repeat=5, number=1)) * 1000


if __name__ == "__main__":
    print("| n | Thời gian (ms) | Tỉ lệ so với dòng trước |")
    print("|---:|---:|---:|")
    previous = None
    for n in (25_000, 50_000, 100_000):
        current = measure_ms(n)
        ratio = "-" if previous is None else f"{current / previous:.2f}x"
        print(f"| {n} | {current:.3f} | {ratio} |")
        previous = current
