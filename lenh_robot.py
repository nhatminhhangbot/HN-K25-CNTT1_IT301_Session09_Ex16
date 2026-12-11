"""Giải nén chuỗi lệnh di chuyển cho robot xếp hàng trong kho Tiki."""


def decode_v1(commands):
    """Chuỗi lệnh đầy đủ sau khi giải nén; k[...] nghĩa là lặp k lần phần trong ngoặc; sai cú pháp báo ValueError("Chuỗi lệnh không hợp lệ")."""
    # Giải pháp 1: Dùng Stack tường minh duyệt tuần tự chuỗi đầu vào một lần duy nhất từ trái sang phải. Dùng một ngăn xếp lưu trạng thái (danh sách ký tự tích lũy ở tầng ngoài, hệ số lặp k) mỗi khi gặp '[' và lấy ra để nhân bản chuỗi khi gặp ']'.
    if not isinstance(commands, str):
        raise ValueError("Chuỗi lệnh không hợp lệ")

    stack = []
    curr_chars = []
    curr_num = 0
    has_num = False

    for ch in commands:
        if "0" <= ch <= "9":
            if not has_num and ch == "0":
                raise ValueError("Chuỗi lệnh không hợp lệ")
            curr_num = curr_num * 10 + (ord(ch) - 48)
            has_num = True
        elif ch == "[":
            if not has_num:
                raise ValueError("Chuỗi lệnh không hợp lệ")
            stack.append((curr_chars, curr_num))
            curr_chars = []
            curr_num = 0
            has_num = False
        elif ch == "]":
            if not stack or has_num:
                raise ValueError("Chuỗi lệnh không hợp lệ")
            prev_chars, repeat_count = stack.pop()
            prev_chars.extend(curr_chars * repeat_count)
            curr_chars = prev_chars
        elif ch in ("L", "R", "U", "D"):
            if has_num:
                raise ValueError("Chuỗi lệnh không hợp lệ")
            curr_chars.append(ch)
        else:
            raise ValueError("Chuỗi lệnh không hợp lệ")

    if stack or has_num:
        raise ValueError("Chuỗi lệnh không hợp lệ")

    return "".join(curr_chars)


def decode_v2(commands):
    """Cùng kết quả với decode_v1, cài theo giải pháp thứ hai."""
    # Giải pháp 2: Dùng kỹ thuật phân tích đệ quy. Mỗi cặp ngoặc [...] được xử lý bởi một lời gọi hàm đệ quy parse(idx), trả về danh sách ký tự đã giải nén của tầng đó cùng vị trí dấu ']' đóng ngoặc.
    if not isinstance(commands, str):
        raise ValueError("Chuỗi lệnh không hợp lệ")

    length = len(commands)

    def parse(idx):
        res = []
        curr_num = 0
        has_num = False

        while idx < length:
            ch = commands[idx]
            if "0" <= ch <= "9":
                if not has_num and ch == "0":
                    raise ValueError("Chuỗi lệnh không hợp lệ")
                curr_num = curr_num * 10 + (ord(ch) - 48)
                has_num = True
                idx += 1
            elif ch == "[":
                if not has_num:
                    raise ValueError("Chuỗi lệnh không hợp lệ")
                sub_chars, next_idx = parse(idx + 1)
                if next_idx >= length or commands[next_idx] != "]":
                    raise ValueError("Chuỗi lệnh không hợp lệ")
                res.extend(sub_chars * curr_num)
                curr_num = 0
                has_num = False
                idx = next_idx + 1
            elif ch == "]":
                if has_num:
                    raise ValueError("Chuỗi lệnh không hợp lệ")
                return res, idx
            elif ch in ("L", "R", "U", "D"):
                if has_num:
                    raise ValueError("Chuỗi lệnh không hợp lệ")
                res.append(ch)
                idx += 1
            else:
                raise ValueError("Chuỗi lệnh không hợp lệ")

        if has_num:
            raise ValueError("Chuỗi lệnh không hợp lệ")
        return res, idx

    final_chars, final_idx = parse(0)
    if final_idx != length:
        raise ValueError("Chuỗi lệnh không hợp lệ")

    return "".join(final_chars)


def route_message(commands):
    """Thông báo cho bảng điều khiển robot, dùng giải pháp đã chọn."""
    try:
        decoded = decode_v1(commands)
    except ValueError as err:
        return f"Từ chối: {err}"

    total_steps = len(decoded)
    if total_steps > 12:
        return f"{total_steps} bước: {decoded[:12]}..."
    return f"{total_steps} bước: {decoded}"


if __name__ == "__main__":
    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))
