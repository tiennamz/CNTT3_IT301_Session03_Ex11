"""Đọc số tiền người dùng nhập ở ô "Số tiền chuyển" trên ví MoMo."""


DIGITS = "0123456789"


def digits_value(digits):
    """Giá trị số nguyên của chuỗi chỉ gồm chữ số, ví dụ "2024" thành 2024; chuỗi rỗng hoặc có ký tự khác chữ số trả về None."""
    if digits == "":
        return None
    if len(digits) == 1:
        if digits in DIGITS:
            return DIGITS.index(digits)
        return None

    last_char = digits[-1]
    if last_char not in DIGITS:
        return None

    # Phần ghép: giá trị phần đầu * 10 + giá trị chữ số cuối
    prefix_value = digits_value(digits[:-1])
    if prefix_value is None:
        return None
        
    return prefix_value * 10 + DIGITS.index(last_char)


def parse_amount(text):
    """Số tiền (số nguyên) từ chuỗi người dùng nhập, ví dụ " 1.234.567đ " thành 1234567; không hợp lệ trả về None."""
    cleaned = text.strip().lower()
    if cleaned == "":
        return None

    if cleaned.endswith("đ"):
        cleaned = cleaned[:-1].strip()
        if cleaned == "":
            return None

    if "." not in cleaned:
        return digits_value(cleaned)

    groups = cleaned.split(".")
    first_group = groups[0]
    if not (1 <= len(first_group) <= 3) or digits_value(first_group) is None:
        return None

    for group in groups[1:]:
        if len(group) != 3 or digits_value(group) is None:
            return None

    return digits_value("".join(groups))


def total_amounts(texts):
    """Bộ (tổng các số tiền hợp lệ, số dòng không hợp lệ) của list chuỗi texts."""
    if not texts:
        return (0, 0)

    amount = parse_amount(texts[0])
    rest_total, rest_invalid = total_amounts(texts[1:])
    if amount is None:
        return (rest_total, rest_invalid + 1)
    return (rest_total + amount, rest_invalid)


if __name__ == "__main__":
    for text in ("50000", "1.234.567đ", " 20.000 đ ", "0", "1.23.456", "12a", "", ".500", "1.000."):
        print(repr(text), "->", parse_amount(text))
    print("Tổng hóa đơn chia nhóm:", total_amounts(["120.000đ", "85.500", "abc", "1.000.000đ"]))
