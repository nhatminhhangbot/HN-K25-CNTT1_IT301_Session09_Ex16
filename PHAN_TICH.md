# Phân tích và thiết kế: giải nén chuỗi lệnh robot

## 1. Input / Output

| Hàm                       | Đầu vào (kiểu dữ liệu)                                                                           | Trả về khi hợp lệ                                                                                                                                                                                            | Trả về trong các bẫy                                                                                                                                                                                                                                                          |
| ------------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `decode_v1(commands)`     | `commands`: `str` (chuỗi nén chứa các ký tự `L`, `R`, `U`, `D`, chữ số `0-9` và ngoặc `[`, `]`). | `str`: chuỗi lệnh di chuyển đầy đủ sau khi giải nén (ví dụ: `"3[R]U"` -> `"RRRU"`, `"R2[]L"` -> `"RL"`, `""` -> `""`).                                                                                       | Ném ngoại lệ `ValueError("Chuỗi lệnh không hợp lệ")` đối với tất cả các bẫy: thiếu ngoặc đóng (`"3[R"`), thừa ngoặc đóng (`"2]R"`, `"R]["`), thiếu số (`"[R]"`), số 0 (`"0[R]"`), số không kèm ngoặc (`"3R"`, `"2[R]3"`), ký tự lạ (`"2[x]"`), hoặc đầu vào không phải `str`. |
| `decode_v2(commands)`     | `commands`: `str` (giống `decode_v1`).                                                           | `str`: chuỗi lệnh đầy đủ trùng khớp hoàn toàn với kết quả của `decode_v1`.                                                                                                                                   | Ném ngoại lệ `ValueError("Chuỗi lệnh không hợp lệ")` ở mọi bẫy cú pháp tương tự `decode_v1`. Riêng bẫy lồng 3.000 tầng trên môi trường mặc định (giới hạn đệ quy 1.000) sẽ gặp `RecursionError`.                                                                              |
| `route_message(commands)` | `commands`: `str` (chuỗi nén nhận từ hệ thống điều khiển trung tâm).                             | `str`: định dạng `"<số_bước> bước: <chuỗi>"`. Nếu số bước <= 12, in toàn bộ chuỗi (ví dụ: `"9 bước: LRRRLRRRD"`). Nếu số bước > 12, chỉ in 12 ký tự đầu kèm dấu `...` (ví dụ: `"20 bước: RRRRRRRRRRRR..."`). | Không làm dừng chương trình; bắt `ValueError` và trả về chuỗi thông báo `"Từ chối: Chuỗi lệnh không hợp lệ"`. Với bẫy lồng 3.000 tầng, trả về `"1 bước: R"` trong dưới 2 giây.                                                                                                |

## 2. Giải pháp 1

**Ý tưởng**:
Sử dụng cấu trúc dữ liệu ngăn xếp (Stack) tường minh để duyệt tuần tự chuỗi đầu vào một lần duy nhất từ trái sang phải. Chương trình duy trì danh sách các ký tự đang xây dựng ở tầng hiện tại (`curr_chars`) và số lần lặp đang đọc (`curr_num`); khi gặp dấu `[` sẽ đẩy cặp `(curr_chars, curr_num)` vào ngăn xếp và đặt lại trạng thái cho tầng con, còn khi gặp `]` sẽ lấy trạng thái tầng ngoài ra khỏi ngăn xếp và nối `curr_chars * k` vào cuối danh sách tầng ngoài.

**Minh họa trên ví dụ ở mục 1**:
Xét chuỗi `"2[L3[R]]D"`:

1. Đọc `'2'` -> ghi nhận hệ số lặp `curr_num = 2`.
2. Đọc `'['` -> đẩy `([], 2)` vào ngăn xếp; đặt lại `curr_chars = []`, `curr_num = 0`.
3. Đọc `'L'` -> thêm vào danh sách hiện tại: `curr_chars = ['L']`.
4. Đọc `'3'` -> ghi nhận hệ số lặp `curr_num = 3`.
5. Đọc `'['` -> đẩy `(['L'], 3)` vào ngăn xếp; đặt lại `curr_chars = []`, `curr_num = 0`.
6. Đọc `'R'` -> thêm vào danh sách hiện tại: `curr_chars = ['R']`.
7. Đọc `']'` -> lấy `(['L'], 3)` từ ngăn xếp, nối `['R'] * 3` vào `['L']` -> `curr_chars = ['L', 'R', 'R', 'R']`.
8. Đọc `']'` -> lấy `([], 2)` từ ngăn xếp, nối `['L', 'R', 'R', 'R'] * 2` vào `[]` -> `curr_chars = ['L', 'R', 'R', 'R', 'L', 'R', 'R', 'R']`.
9. Đọc `'D'` -> thêm `'D'` vào `curr_chars`, ghép thành chuỗi kết quả `"LRRRLRRRD"`.

**Mã giả**:

```text
HÀM decode_v1(commands):
    stack <- danh sách rỗng
    curr_chars <- danh sách rỗng
    curr_num <- 0
    has_num <- False

    VỚI MỖI ký tự ch TRONG commands:
        NẾU ch là chữ số ('0'..'9'):
            NẾU NOT has_num VÀ ch == '0':
                BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
            curr_num <- curr_num * 10 + giá_trị_số(ch)
            has_num <- True
        NGƯỢC LẠI NẾU ch == '[':
            NẾU NOT has_num:
                BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
            ĐẨY (curr_chars, curr_num) VÀO stack
            curr_chars <- danh sách rỗng
            curr_num <- 0
            has_num <- False
        NGƯỢC LẠI NẾU ch == ']':
            NẾU stack rỗng HOẶC has_num:
                BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
            (prev_chars, k) <- LẤY PHẦN TỬ ĐỈNH CỦA stack
            NỐI (curr_chars nhân bản k lần) VÀO prev_chars
            curr_chars <- prev_chars
        NGƯỢC LẠI NẾU ch thuộc {'L', 'R', 'U', 'D'}:
            NẾU has_num:
                BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
            THÊM ch VÀO curr_chars
        NGƯỢC LẠI:
            BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")

    NẾU stack không rỗng HOẶC has_num:
        BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")

    TRẢ VỀ ghép_chuỗi(curr_chars)
```

## 3. Giải pháp 2

**Ý tưởng**:
Sử dụng kỹ thuật phân tích đệ quy, coi mỗi cặp ngoặc `[...]` là một bài toán con có cấu trúc tự đồng dạng với chuỗi ban đầu. Khi gặp dấu `[`, hàm đệ quy `parse(idx + 1)` được gọi để giải nén toàn bộ nội dung bên trong cho tới khi chạm dấu `]` tương ứng, sau đó trả về danh sách ký tự con cùng chỉ số kế tiếp để tầng cha nhân bản lên `k` lần.

**Minh họa trên ví dụ ở mục 1**:
Xét chuỗi `"2[L3[R]]D"`:

1. `parse(0)` đọc `'2'`, `curr_num = 2`, `has_num = True`, `idx = 1`.
2. `parse(0)` gặp `'['` tại chỉ số `1` -> gọi đệ quy `parse(2)`.
3. `parse(2)` đọc `'L'` (`res = ['L']`, `idx = 3`), đọc `'3'` (`curr_num = 3`, `has_num = True`, `idx = 4`), gặp `'['` tại chỉ số `4` -> gọi đệ quy `parse(5)`.
4. `parse(5)` đọc `'R'` (`res = ['R']`, `idx = 6`), gặp `']'` tại chỉ số `6` -> trả về `(['R'], 6)`.
5. `parse(2)` nhận `(['R'], 6)`, kiểm tra vị trí `6` đúng là `']'`, nối `['R'] * 3` vào `res` -> `res = ['L', 'R', 'R', 'R']`, đặt lại trạng thái và nhảy tới `idx = 7`.
6. `parse(2)` gặp `']'` tại chỉ số `7` -> trả về `(['L', 'R', 'R', 'R'], 7)`.
7. `parse(0)` nhận `(['L', 'R', 'R', 'R'], 7)`, nhân bản `2` lần thành `['L', 'R', 'R', 'R', 'L', 'R', 'R', 'R']`, nhảy tới `idx = 8`.
8. `parse(0)` đọc `'D'` -> `res = ['L', 'R', 'R', 'R', 'L', 'R', 'R', 'R', 'D']`, `idx = 9`; kết thúc chuỗi hợp lệ và ghép thành `"LRRRLRRRD"`.

**Mã giả**:

```text
HÀM decode_v2(commands):
    HÀM CON parse(idx):
        res <- danh sách rỗng
        curr_num <- 0
        has_num <- False

        TRONG KHI idx < độ_dài(commands):
            ch <- commands[idx]
            NẾU ch là chữ số ('0'..'9'):
                NẾU NOT has_num VÀ ch == '0':
                    BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
                curr_num <- curr_num * 10 + giá_trị_số(ch)
                has_num <- True
                idx <- idx + 1
            NGƯỢC LẠI NẾU ch == '[':
                NẾU NOT has_num:
                    BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
                (sub_chars, next_idx) <- parse(idx + 1)
                NẾU next_idx >= độ_dài(commands) HOẶC commands[next_idx] != ']':
                    BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
                NỐI (sub_chars nhân bản curr_num lần) VÀO res
                curr_num <- 0
                has_num <- False
                idx <- next_idx + 1
            NGƯỢC LẠI NẾU ch == ']':
                NẾU has_num:
                    BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
                TRẢ VỀ (res, idx)
            NGƯỢC LẠI NẾU ch thuộc {'L', 'R', 'U', 'D'}:
                NẾU has_num:
                    BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
                THÊM ch VÀO res
                idx <- idx + 1
            NGƯỢC LẠI:
                BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")

        NẾU has_num:
            BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
        TRẢ VỀ (res, idx)

    (final_chars, final_idx) <- parse(0)
    NẾU final_idx != độ_dài(commands):
        BÁO LỖI ValueError("Chuỗi lệnh không hợp lệ")
    TRẢ VỀ ghép_chuỗi(final_chars)
```

## 4. Đo thời gian và số thao tác

| Kích thước                                       | Giải pháp 1 (giây) | Giải pháp 2 (giây)   | Số thao tác GP1 | Số thao tác GP2              |
| ------------------------------------------------ | ------------------ | -------------------- | --------------- | ---------------------------- |
| Lồng 1.000 tầng (`1[` x 1000 + `R` + `]` x 1000) | 0.001132           | Lỗi `RecursionError` | 6,002           | Tràn ngăn xếp (> 1.000 tầng) |
| Lồng 2.000 tầng (`1[` x 2000 + `R` + `]` x 2000) | 0.002286           | Lỗi `RecursionError` | 12,002          | Tràn ngăn xếp (> 1.000 tầng) |
| Lồng 4.000 tầng (`1[` x 4000 + `R` + `]` x 4000) | 0.009672           | Lỗi `RecursionError` | 24,002          | Tràn ngăn xếp (> 1.000 tầng) |
| Chuỗi phẳng 100.000 ký tự (`R` x 100.000)        | 0.074479           | 0.067298             | 200,000         | 200,000                      |

Phiên bản Python và máy đo: Python 3.14, Windows 10

## 5. So sánh

| Tiêu chí             | Giải pháp 1                                                                                                                                                            | Giải pháp 2                                                                                                                          |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Thời gian (Big-O)    | `O(N + M)` (với `N` là độ dài chuỗi nén, `M` là độ dài chuỗi giải nén); duyệt một lượt và nối tham chiếu ký tự.                                                        | `O(N + M)`; cùng bậc tiệm cận nhưng tốn thêm chi phí tạo khung gọi hàm đệ quy.                                                       |
| Bộ nhớ phụ (Big-O)   | `O(D + M)` trên Heap (với `D` là độ sâu lồng tối đa), chỉ lưu từng cặp `(curr_chars, curr_num)`.                                                                       | `O(D + M)` trên Call Stack; mỗi tầng lồng tốn một khung gọi hàm của trình thông dịch.                                                |
| Kết quả đo           | Nhanh và ổn định trên chuỗi lồng sâu: 0.001132 giây (1.000 tầng), 0.002286 giây (2.000 tầng), 0.009672 giây (4.000 tầng); chuỗi phẳng 100.000 ký tự mất 0.074479 giây. | Nhanh trên chuỗi phẳng 100.000 ký tự (0.067298 giây), nhưng báo `RecursionError` từ mức lồng 1.000 tầng do giới hạn đệ quy mặc định. |
| Dễ đọc, dễ bảo trì   | Logic tuyến tính một vòng lặp, trạng thái rõ ràng, dễ theo dõi và gỡ lỗi.                                                                                              | Cấu trúc phân rã theo ngoặc tự nhiên, gọn gàng nhưng khó kiểm soát khi độ sâu lồng lớn.                                              |
| Phù hợp với bối cảnh | Rất phù hợp cho robot kho Tiki có bộ nhớ hạn chế và gặp chuỗi lồng tới trên 3.000 tầng, không dừng giữa chừng.                                                         | Không phù hợp cho vận hành thực tế vì giới hạn đệ quy mặc định của Python gây sập luồng xử lý trên chuỗi lồng sâu.                   |

**Giải pháp được chọn và lý do**:
Chọn **Giải pháp 1 (`decode_v1` - dùng Stack tường minh)** cho `route_message`. Giải pháp 1 dùng ngăn xếp trên Heap nên xử lý trơn tru chuỗi lồng 3.000 tầng (chỉ mất vài mili-giây, dưới ngưỡng 2 giây, không gặp `RecursionError`), phù hợp với phần cứng hạn chế của robot và đảm bảo phản hồi kết quả hoặc từ chối rõ ràng ngay lập tức.

## 6. Chạy tay

Chạy tay trên chuỗi `"2[L3[R]]D"`:

| Ký tự | Giải pháp 1                                                                                                                       | Giải pháp 2                                                                                                                              |
| ----- | --------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `'2'` | `curr_num = 2`, `has_num = True`, `curr_chars = []`, `stack = []`                                                                 | `parse(0)`: đọc `'2'`, `curr_num = 2`, `has_num = True`, `idx = 1`                                                                       |
| `'['` | Đẩy `([], 2)` vào `stack`; `curr_chars = []`, `curr_num = 0`, `has_num = False`                                                   | `parse(0)`: gặp `'['`, gọi đệ quy `parse(2)`                                                                                             |
| `'L'` | `curr_chars = ['L']`, `stack = [([], 2)]`                                                                                         | `parse(2)`: đọc `'L'`, `res = ['L']`, `idx = 3`                                                                                          |
| `'3'` | `curr_num = 3`, `has_num = True`, `curr_chars = ['L']`, `stack = [([], 2)]`                                                       | `parse(2)`: đọc `'3'`, `curr_num = 3`, `has_num = True`, `idx = 4`                                                                       |
| `'['` | Đẩy `(['L'], 3)` vào `stack`; `curr_chars = []`, `curr_num = 0`, `has_num = False`                                                | `parse(2)`: gặp `'['`, gọi đệ quy `parse(5)`                                                                                             |
| `'R'` | `curr_chars = ['R']`, `stack = [([], 2), (['L'], 3)]`                                                                             | `parse(5)`: đọc `'R'`, `res = ['R']`, `idx = 6`                                                                                          |
| `']'` | Lấy `(['L'], 3)` từ `stack`, nối `['R'] * 3` -> `curr_chars = ['L', 'R', 'R', 'R']`, `stack = [([], 2)]`                          | `parse(5)` gặp `']'` trả về `(['R'], 6)`; `parse(2)` nối `['R'] * 3` -> `res = ['L', 'R', 'R', 'R']`, `idx = 7`                          |
| `']'` | Lấy `([], 2)` từ `stack`, nối `['L', 'R', 'R', 'R'] * 2` -> `curr_chars = ['L', 'R', 'R', 'R', 'L', 'R', 'R', 'R']`, `stack = []` | `parse(2)` gặp `']'` trả về `(['L', 'R', 'R', 'R'], 7)`; `parse(0)` nhân đôi thành `['L', 'R', 'R', 'R', 'L', 'R', 'R', 'R']`, `idx = 8` |
| `'D'` | Thêm `'D'` vào `curr_chars`; kết thúc vòng lặp, ghép chuỗi trả về `"LRRRLRRRD"`                                                   | `parse(0)`: đọc `'D'`, `res = ['L', 'R', 'R', 'R', 'L', 'R', 'R', 'R', 'D']`, `idx = 9`; trả về `"LRRRLRRRD"`                            |

**Độ sâu lồng lớn nhất mỗi giải pháp chịu được**: Giải pháp 1 chịu được độ sâu rất lớn (chỉ giới hạn bởi bộ nhớ RAM của máy); Giải pháp 2 chịu được tối đa khoảng 997 tầng trên cấu hình Python mặc định (`sys.getrecursionlimit() = 1000`).
