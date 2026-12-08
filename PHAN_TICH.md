# Phân tích và thiết kế: đọc số tiền người dùng nhập

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| digits_value | digits (str): chuỗi ký tự cần đổi sang số nguyên | int: giá trị số nguyên của chuỗi chữ số (ví dụ "2024" -> 2024, "007" -> 7, "0" -> 0) | Bẫy 3 (ký tự lạ): "12a", "-5" -> None; Bẫy 4 (chuỗi rỗng): "" -> None |
| parse_amount | text (str): chuỗi số tiền người dùng nhập | int: số tiền nguyên sau khi chuẩn hóa và kiểm tra nhóm (ví dụ "50000" -> 50000, "1.234.567đ" -> 1234567, " 20.000 đ " -> 20000, "0" -> 0) | Bẫy 1 (chữ đ và khoảng trắng): " 20.000 đ " -> 20000, "đ" -> None; Bẫy 2 (nhóm chữ số sai): "1.23.456", "1234.567", ".500", "1.000.", "1..000" -> None; Bẫy 3 (ký tự lạ): "12a", "-5.000", "5,000" -> None; Bẫy 4 (rỗng / số 0): "", "   " -> None, "0" -> 0 |
| total_amounts | texts (list[str]): danh sách các chuỗi số tiền | tuple[int, int]: (tổng_hợp_lệ, 0) khi mọi dòng đều hợp lệ | Bẫy 5 (tổng có dòng sai): ["120.000đ", "85.500", "abc", "1.000.000đ"] -> (1205500, 1); list rỗng [] -> (0, 0) |

## 2. Ba câu hỏi kiểm tra

| Câu hỏi | digits_value | total_amounts |
|---|---|---|
| Cơ sở | digits == "" trả về None; len(digits) == 1 trả về DIGITS.index(digits) nếu nằm trong DIGITS, ngược lại trả về None. | texts rỗng (not texts) trả về (0, 0). |
| Phần ghép | Lấy giá trị phần tiền tố prefix_value = digits_value(digits[:-1]); nếu prefix_value is None thì trả về None, ngược lại trả về prefix_value * 10 + DIGITS.index(digits[-1]). | Xử lý phần tử đầu amount = parse_amount(texts[0]) và phần còn lại (rest_total, rest_invalid) = total_amounts(texts[1:]). Nếu amount is None trả về (rest_total, rest_invalid + 1), ngược lại trả về (rest_total + amount, rest_invalid). |
| Tiến về cơ sở | Mỗi lần gọi đệ quy cắt bỏ 1 ký tự ở cuối (digits[:-1]), độ dài chuỗi giảm đi 1 nên chắc chắn tiến về độ dài 1 (hoặc 0). | Mỗi lần gọi đệ quy truyền phần danh sách bỏ phần tử đầu (texts[1:]), độ dài danh sách giảm đi 1 nên chắc chắn tiến về danh sách rỗng []. |

## 3. Chạy tay digits_value("305"); None được truyền lên thế nào

Chạy tay digits_value("305"):

1. Đi xuống (gọi đệ quy):
   - Tầng 1: digits_value("305") -> kiểm tra '5' hợp lệ, gọi digits_value("30")
   - Tầng 2: digits_value("30") -> kiểm tra '0' hợp lệ, gọi digits_value("3")
   - Tầng 3: digits_value("3") -> trường hợp cơ sở (len == 1, '3' thuộc DIGITS) -> trả về 3
2. Quay lên (ghép kết quả):
   - Tầng 2 nhận prefix_value = 3 -> tính 3 * 10 + 0 = 30 -> trả về 30
   - Tầng 1 nhận prefix_value = 30 -> tính 30 * 10 + 5 = 305 -> trả về 305

Cách None được truyền lên khi gặp ký tự lạ:

- Nếu ký tự lạ nằm ở tầng trên (ví dụ "12a"): ngay khi kiểm tra last_char not in DIGITS, tầng đó trả về None lập tức mà không cần tính tiếp.
- Nếu ký tự lạ nằm ở tầng sâu hơn (ví dụ "1a3"):
  - digits_value("1a3") kiểm tra '3' hợp lệ rồi gọi digits_value("1a").
  - digits_value("1a") thấy 'a' không nằm trong DIGITS nên trả về None.
  - Khi quay lên digits_value("1a3"), biến prefix_value nhận giá trị None. Nhờ điều kiện kiểm tra if prefix_value is None: return None, hàm không thực hiện phép nhân prefix_value * 10 (tránh lỗi TypeError) mà truyền thẳng None lên tầng gọi nó. Cứ như vậy, None được lan truyền nguyên vẹn lên đến lời gọi ngoài cùng.

## 4. Các bước của parse_amount

Thứ tự thực hiện trong parse_amount(text):

1. Bước 1 — Bỏ khoảng trắng hai đầu (text.strip()): Nếu chuỗi sau khi cắt rỗng thì trả về None.
2. Bước 2 — Bỏ chữ đ ở cuối và khoảng trắng trước nó: Nếu chuỗi kết thúc bằng "đ", bỏ "đ" rồi .strip() phần còn lại; nếu rỗng (ví dụ đầu vào là "đ") thì trả về None.
3. Bước 3 — Kiểm tra dấu chấm và quy tắc nhóm hàng nghìn:
   - Nếu không có dấu chấm: chuyển thẳng sang Bước 4.
   - Nếu có dấu chấm: tách theo dấu chấm thành các nhóm; kiểm tra nhóm đầu có độ dài từ 1 đến 3, các nhóm sau có độ dài đúng 3, và từng nhóm đều là chuỗi chữ số hợp lệ (qua digits_value).
4. Bước 4 — Đọc chữ số: Ghép các nhóm hợp lệ lại (hoặc đọc trực tiếp chuỗi không dấu chấm) bằng digits_value(...) để lấy kết quả số nguyên.

Vì sao phải theo thứ tự này?
- Phải bỏ khoảng trắng hai đầu trước khi kiểm tra endswith("đ"), vì đầu vào như " 20.000 đ " có dấu cách sau chữ đ; nếu không strip() trước thì endswith("đ") sẽ sai.
- Phải bỏ chữ đ và khoảng trắng trước nó xong mới kiểm tra nhóm, vì nếu để "567đ" trong "1.234.567đ" thì nhóm cuối có độ dài 4 ("567đ") và chứa ký tự 'đ', làm bước kiểm tra nhóm/chữ số báo lỗi oan.
- Phải kiểm tra quy tắc nhóm trước khi ghép lại đọc bằng digits_value, vì nếu bỏ dấu chấm trước rồi mới đọc thì các chuỗi sai cấu trúc như "1.23.456" hay "1234.567" sẽ bị đọc nhầm thành 123456 và 1234567.

## 5. Bỏ chữ số cuối và bỏ chữ số đầu

| Tiêu chí | Bỏ chữ số cuối (digits[:-1] và digits[-1]) | Bỏ chữ số đầu (digits[0] và digits[1:]) |
|---|---|---|
| Công thức ghép | val(digits[:-1]) * 10 + digit(digits[-1]) | digit(digits[0]) * 10^(len - 1) + val(digits[1:]) |
| Thông tin cần thêm | Không cần biết độ dài chuỗi còn lại; chỉ cần nhân kết quả phần đầu với 10 rồi cộng chữ số cuối. | Cần biết độ dài phần đuôi (len(digits) - 1) để tính lũy thừa 10^(len - 1) nhân với chữ số đầu. |
| Xử lý số 0 ở đầu | Tự nhiên: "007" -> 0 * 10 + 7 = 7. | Cũng ra 7, nhưng mỗi tầng đều phải tính 10 ** (len(digits) - 1). |

## 6. Bộ dữ liệu thử

| STT | Đầu vào | Bẫy kiểm tra | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | " 20.000 đ " | Bẫy 1 (chữ đ và khoảng trắng) | 20000 | 20000 |
| 2 | "đ" | Bẫy 1 (chỉ có chữ đ) | None | None |
| 3 | "1.23.456" | Bẫy 2 (nhóm chữ số sai) | None | None |
| 4 | ".500" | Bẫy 2 (dấu chấm ở đầu) | None | None |
| 5 | "1.000." | Bẫy 2 (dấu chấm ở cuối) | None | None |
| 6 | "12a" | Bẫy 3 (ký tự lạ) | None | None |
| 7 | "-5.000" | Bẫy 3 (dấu âm) | None | None |
| 8 | "" | Bẫy 4 (chuỗi rỗng) | None | None |
| 9 | "0" | Bẫy 4 (số 0 hợp lệ) | 0 | 0 |
| 10 | ["120.000đ", "85.500", "abc", "1.000.000đ"] | Bẫy 5 (tổng có dòng sai) | (1205500, 1) | (1205500, 1) |

## 7. Độ phức tạp

- digits_value(digits) theo d (số chữ số):
  - Hàm thực hiện tối đa d lời gọi đệ quy (mỗi lần giảm 1 ký tự).
  - Nếu chỉ tính số tầng đệ quy với thao tác O(1) mỗi tầng thì là O(d); nhưng vì trong Python phép cắt chuỗi digits[:-1] tạo chuỗi mới tốn O(k) ở tầng có độ dài k, tổng chi phí thời gian thực tế là d + (d - 1) + ... + 1 = O(d^2).
- total_amounts(texts) theo n (số dòng), mỗi dòng tối đa d chữ số:
  - Hàm thực hiện n lời gọi đệ quy (mỗi lần xử lý 1 dòng).
  - Mỗi dòng gọi parse_amount tốn O(d^2) (hoặc O(d) nếu bỏ qua chi phí slice chuỗi), cộng thêm chi phí cắt danh sách texts[1:] tốn O(n) ở mỗi tầng.
  - Tổng độ phức tạp thời gian: O(n * d^2 + n^2) (tính cả chi phí slice chuỗi và slice list trong Python), hoặc O(n * d) nếu xét theo số bước duyệt phần tử không tính chi phí cấp phát slice.
