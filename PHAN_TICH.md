# Phân tích và thiết kế: Quay lại, Tiến tới VnExpress

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bài đang đọc | `"1"` (str) | `Đang đọc: A100` (hoặc mã hiện tại) | Không thay đổi lịch sử. |
| 2. Mở bài | `"2"`, mã bài (str), ví dụ `a201` | `Đang đọc: A201` | `Lỗi: Mã bài phải có dạng A và 3 chữ số` hoặc `Lỗi: Bạn đang đọc bài A201`. |
| 3. Quay lại | `"3"` (str) | `Đang đọc: <mã trước đó>` | `Lỗi: Không có bài để quay lại` khi back rỗng. |
| 4. Tiến tới | `"4"` (str) | `Đang đọc: <mã tiếp theo>` | `Lỗi: Không có bài để tiến tới` khi forward rỗng. |
| 5. Xem lịch sử | `"5"`, menu phụ `"1"` (back) hoặc `"2"` (forward) | Ví dụ `A201, A100`, bài sẽ tới trước đứng đầu | `(trống)` nếu không có bài; `Lựa chọn không hợp lệ.` nếu menu phụ sai. |
| 6. Thoát | `"6"` (str) | `Cảm ơn bạn đã đọc VnExpress!` | Kết thúc vòng lặp. |
| Menu chính sai | Ví dụ `"x"`, `"0"`, `"7"`, chuỗi rỗng | Không thực hiện nghiệp vụ | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

### Các bẫy dữ liệu

- **Bẫy 1:** Mở A201, A202, quay lại A201, mở A305. Sau khi mở A305, forward rỗng; tiến tới báo `Lỗi: Không có bài để tiến tới`. Mã sai hoặc mở trùng không được xóa forward.
- **Bẫy 2:** Mở lần lượt A201 đến A208 từ A100. Kết quả current = A208, back = [A203, A204, A205, A206, A207]. A207 (bài vừa đọc) luôn được giữ ở cuối.
- **Bẫy 3:** Mở A201, A202, quay lại hai lần được A201 rồi A100. Tiến tới hai lần được A201 rồi A202. Cả hai cấu trúc đều lấy phần tử ở cuối trước (LIFO).
- **Bẫy 4:** `history(reader, "back")` và `history(reader, "forward")` trả về list mới theo thứ tự đảo ngược; không sử dụng pop hay reverse tại chỗ. Xem nhiều lần không làm thay đổi dữ liệu.
- **Bẫy 5:** `check_code()` chuẩn hóa chữ thường và khoảng trắng hai đầu. Các mã `B12`, `A12`, `A1234`, `Aabc` và chuỗi rỗng bị từ chối. Mở trùng, điều hướng khi rỗng và menu sai đều báo lỗi và quay lại menu chính.

## 2. Luồng chương trình

### 2.1. Cấu trúc dữ liệu

- `current`: chuỗi mã bài đang đọc, khởi tạo `A100`.
- `back`: `deque(maxlen=5)`, trái là cũ nhất, phải là gần nhất.
- `forward`: list làm stack, trái là đáy, phải là đỉnh.

### 2.2. Mã giả nghiệp vụ

```text
visit(reader, text):
    code = check_code(text)
    nếu code == current: báo ValueError
    back.append(current)  # tự bỏ bài cũ nhất nếu đã đủ 5
    current = code
    forward.clear()
    trả về current

go_back(reader):
    nếu back rỗng: báo ValueError
    forward.append(current)
    current = back.pop()
    trả về current

go_forward(reader):
    nếu forward rỗng: báo ValueError
    back.append(current)
    current = forward.pop()
    trả về current

history(reader, which):
    chọn back hoặc forward theo which
    trả về list mới theo thứ tự từ cuối về đầu
```

### 2.3. Mã giả menu

```text
Khởi tạo Reader
Lặp:
    In menu chính và đọc lựa chọn
    Thử:
        1: in current
        2: nhập mã, gọi visit, in mã trả về
        3: gọi go_back, in mã trả về
        4: gọi go_forward, in mã trả về
        5: in menu phụ
           1: gọi history(reader, "back")
           2: gọi history(reader, "forward")
           khác: in lỗi menu phụ, quay về menu chính
           in danh sách nối bằng dấu phẩy hoặc (trống)
        6: in lời cảm ơn, thoát vòng lặp
        khác: in lỗi menu chính
    Nếu ValueError: in "Lỗi: " + thông báo
    Nếu hết luồng nhập: kết thúc an toàn
```

Chỉ `main.py` thực hiện nhập/xuất. Các hàm nghiệp vụ chỉ thay đổi trạng thái, trả kết quả hoặc phát sinh ValueError; kiểm tra lỗi trước khi thay đổi dữ liệu.

## 3. Trạng thái sau từng thao tác

Ký hiệu: `[]` là rỗng; phần tử phải nhất là đỉnh. Các dòng đầu khớp màn hình mẫu, các dòng còn lại theo chuỗi phím kiểm tra của giảng viên.

| Thao tác | current | back (cũ -> mới) | forward (đáy -> đỉnh) |
|---|---|---|---|
| Khởi tạo | A100 | [] | [] |
| 3: Quay lại (lỗi) | A100 | [] | [] |
| 2: a201 | A201 | [A100] | [] |
| 2: A202 | A202 | [A100, A201] | [] |
| 2: A202 (trùng, lỗi) | A202 | [A100, A201] | [] |
| 2: B12 (mã sai) | A202 | [A100, A201] | [] |
| 3: Quay lại | A201 | [A100] | [A202] |
| 3: Quay lại | A100 | [] | [A202, A201] |
| 5 → 2: Xem tiến tới | A100 | [] | [A202, A201] |
| 4: Tiến tới | A201 | [A100] | [A202] |
| 2: A305 | A305 | [A100, A201] | [] |
| 4: Tiến tới (lỗi) | A305 | [A100, A201] | [] |
| 5 → 1: Xem quay lại | A305 | [A100, A201] | [] |
| 2: A306 | A306 | [A100, A201, A305] | [] |
| 2: A307 | A307 | [A100, A201, A305, A306] | [] |
| 2: A308 | A308 | [A100, A201, A305, A306, A307] | [] |
| 2: A309 | A309 | [A201, A305, A306, A307, A308] | [] |
| 5 → 1: Xem quay lại | A309 | [A201, A305, A306, A307, A308] | [] |
| 5 → 2: Xem tiến tới | A309 | [A201, A305, A306, A307, A308] | [] |
| 5 → x: Menu phụ sai | A309 | [A201, A305, A306, A307, A308] | [] |
| x: Menu chính sai | A309 | [A201, A305, A306, A307, A308] | [] |
| 6: Thoát | A309 | [A201, A305, A306, A307, A308] | [] |

### Minh họa trực quan

```text
Sau khi mở A202:
back:    [A100] [A201] <- đỉnh
current: [A202]
forward: []

Sau khi quay lại hai lần:
back:    []
current: [A100]
forward: [A202] [A201] <- đỉnh
Hiển thị tiến tới: A201, A202

Sau khi tiến tới A201 và mở A305:
back:    [A100] [A201] <- đỉnh
current: [A305]
forward: []             (đã xóa)

Trước khi mở A309:
back:    [A100] [A201] [A305] [A306] [A307]
current: [A308]
forward: []

Sau khi mở A309:
A100 tự rơi ra ở đầu
back:    [A201] [A305] [A306] [A307] [A308] <- đỉnh
current: [A309]
forward: []
Hiển thị quay lại: A308, A307, A306, A305, A201
```

## 4. deque(maxlen) và Big-O

Với list, xóa đầu bằng `pop(0)` hoặc `del items[0]` phải dịch chuyển các phần tử còn lại, tốn O(n) theo số phần tử. Quản lý giới hạn thủ công còn dễ sai chỉ số, xóa nhầm đầu/cuối hoặc quên cắt lịch sử. Với giới hạn cố định 5, chi phí thực tế vẫn bị chặn bởi hằng số, nhưng deque thể hiện đúng ý nghĩa và không cần tự quản lý việc loại bỏ.

`deque(maxlen=5)` khi đầy và được `append()` ở bên phải tự động loại phần tử bên trái (bài cũ nhất). Ví dụ `[A100, A201, A305, A306, A307]` append A308 sẽ thành `[A201, A305, A306, A307, A308]`. Không cần gọi pop hoặc popleft trước khi append.

| Thao tác | Độ phức tạp thời gian |
|---|---|
| List append ở cuối | O(1) khấu hao |
| List pop ở cuối | O(1) khấu hao |
| List pop(0) hoặc insert(0, x) | O(n) |
| Deque append, pop, appendleft, popleft | O(1) |
| Kiểm tra rỗng, xem current | O(1) |
| Xóa forward bằng clear() | O(f), với f là số bài trong forward |
| Xem lịch sử bằng list(reversed(...)) | O(k) thời gian và O(k) bộ nhớ cho k phần tử được xem |
| check_code(text) | O(m), với m là độ dài chuỗi nhập (strip, upper) |
| visit | O(m + f) |
| go_back, go_forward | O(1) khấu hao |

Trong chương trình này `back` luôn có tối đa 5 bài; `forward` cũng tối đa 5 bài vì chỉ có thể thêm vào khi quay lại từ back, và bị xóa khi mở bài mới. Do đó bộ nhớ lịch sử O(1) với giới hạn cố định. Nếu tổng quát giới hạn là N, bộ nhớ lịch sử O(N).

## 5. Kết quả kiểm tra

Chạy `python kiem_tra.py`: 5/5 mục đạt, gồm mở bài, điều hướng, giới hạn deque, xem lịch sử và kiểm tra menu tự động.
