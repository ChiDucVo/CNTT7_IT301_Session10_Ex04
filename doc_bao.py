"""Nghiệp vụ nút Quay lại, Tiến tới trên ứng dụng đọc báo VnExpress.

current là bài đang đọc. back giữ các bài có thể quay lại (gần nhất ở cuối), là deque(maxlen=MAX_BACK): đủ chỗ thì
bài cũ nhất tự rơi ra. forward là list dùng như ngăn xếp (append, pop ở cuối) giữ các bài có thể tiến tới.
"""
from collections import deque

MAX_BACK = 5


class Reader:
    """Có sẵn. Trạng thái người đọc: bắt đầu ở trang chủ "A100"."""
    def __init__(self):
        self.current = "A100"
        self.back = deque(maxlen=MAX_BACK)
        self.forward = []


def check_code(text):
    """Có sẵn. Mã bài viết hoa, bỏ khoảng trắng; dạng "A" + 3 chữ số, sai báo ValueError("Mã bài phải có dạng A và 3 chữ số")."""
    code = text.strip().upper()
    if len(code) != 4 or code[0] != "A" or not code[1:].isdigit():
        raise ValueError("Mã bài phải có dạng A và 3 chữ số")
    return code


def visit(reader, text):
    """Mở bài mới và trả về mã bài đang đọc."""
    code = check_code(text)
    if code == reader.current:
        raise ValueError(f"Bạn đang đọc bài {code}")
    # deque tự loại bài cũ nhất khi đủ 5 phần tử.
    reader.back.append(reader.current)
    reader.current = code
    reader.forward.clear()
    return reader.current


def go_back(reader):
    """Quay lại bài gần nhất trong back."""
    if not reader.back:
        raise ValueError("Không có bài để quay lại")
    reader.forward.append(reader.current)
    reader.current = reader.back.pop()
    return reader.current


def go_forward(reader):
    """Tiến tới bài ở đỉnh forward."""
    if not reader.forward:
        raise ValueError("Không có bài để tiến tới")
    reader.back.append(reader.current)
    reader.current = reader.forward.pop()
    return reader.current


def history(reader, which):
    """Trả về bản sao lịch sử theo thứ tự sẽ mở, không đổi dữ liệu."""
    if which == "back":
        return list(reversed(reader.back))
    if which == "forward":
        return list(reversed(reader.forward))
    raise ValueError("Lựa chọn không hợp lệ.")
