# Phân tích và thiết kế: lịch suất chiếu CGV

Mỗi suất là một list `[mã, phim, giờ "HH:MM", phòng, ghế trống]`. Lịch gốc `shows` giữ **thứ tự lên lịch**; mọi cách xem đều xếp ra list mới.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch theo tiêu chí | Tiêu chí `1`/`2`/`3` (str) | Mỗi suất một dòng `1. S02 \| 09:15 \| P1 \| Doraemon \| 120 ghế` | Bẫy 1: nhóm 42 ghế hiện `S03, S06, S01`. Bẫy 2: cùng 09:15 thì `S02` (P1) trước `S03` (P2); cùng 19:30 thì `S06` (P1) trước `S01` (P3). Bẫy 3: xem xong lịch gốc vẫn `S01..S06`. Tiêu chí khác 1-3: `Lỗi: Tiêu chí phải là 1, 2 hoặc 3` |
| 2. Đặt vé | Mã suất (str), số vé (str → int) | `Đã đặt vé suất S05, còn 0 ghế` | Mã không có: `Lỗi: Không có suất S10`. Bẫy 4: suất 0 ghế: `Lỗi: Suất S04 đã hết vé`; số vé `0`, `50`, `-1`, `2.5`, rỗng với suất còn 42 ghế: `Lỗi: Số vé phải từ 1 đến 42`. Mọi lỗi đều không đổi số ghế |
| 3. Xem suất còn vé | Không | Các suất còn ghế, xếp như tiêu chí 1 | Bẫy 4: suất về 0 ghế không còn xuất hiện |
| 4. Thoát | Không | `Tạm biệt!` | Không |
| Menu chính sai | Chuỗi khác 1-4 | Không | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Bẫy 5 (20.000 suất) không đổi định dạng vào/ra, chỉ yêu cầu mỗi tiêu chí xếp xong trong 2 giây; xem mục 5.

Hàm nghiệp vụ trong `suat_chieu.py` không gọi `input()`, `print()`. Gặp dữ liệu sai thì `raise ValueError(<thông báo>)`, `main.py` bắt và in `Lỗi: <thông báo>`.

## 2. Luồng chương trình

```
shows ← make_shows()
LẶP:
    in menu chính; choice ← nhập
    THỬ:
        choice = "4": in "Tạm biệt!", DỪNG
        choice = "1": in menu phụ; nhập tiêu chí
                      in từng dòng của sort_shows(shows, tiêu chí)
        choice = "2": nhập mã, số vé
                      (mã, còn) ← book(shows, mã, số vé); in kết quả
        choice = "3": in từng dòng của still_open(shows)
        còn lại:      in "Lựa chọn không hợp lệ, ..."
    BẮT ValueError e: in "Lỗi: " + e, quay lại menu
```

Thứ tự kiểm tra trong `book`: có suất không → còn vé không → số vé từ 1 đến số ghế trống. Đủ cả ba mới trừ ghế.

## 3. Khóa tuple của ba tiêu chí, chạy tay tiêu chí 2

| Tiêu chí | Yêu cầu | Khóa |
|---|---|---|
| 1 | giờ tăng, phòng tăng | `(giờ, phòng)` |
| 2 | ghế giảm, giờ tăng, phòng tăng | `(-ghế, giờ, phòng)` |
| 3 | phim A-Z, giờ tăng | `(phim, giờ)` |

**Python so sánh hai tuple** từ trái sang phải: so phần tử đầu, nếu khác nhau thì quyết định ngay; nếu bằng nhau mới so phần tử kế tiếp. Ví dụ `(-42, "09:15", 2) < (-42, "19:30", 1)`: phần đầu bằng nhau, `"09:15" < "19:30"` nên tuple trái nhỏ hơn, không xét tới phòng. Vì vậy phần đầu là tiêu chí chính, các phần sau là tiêu chí phụ.

- Giờ luôn đủ 5 ký tự `HH:MM` nên so chuỗi trùng với so thời gian.
- Số ghế đổi dấu: ghế càng nhiều thì `-ghế` càng nhỏ nên đứng trước. Giờ và phòng giữ nguyên nên vẫn tăng dần.
- Tên phim so theo mã Unicode của ký tự, đúng A-Z với dữ liệu mẫu; đây không phải thứ tự từ điển tiếng Việt đầy đủ (ví dụ chữ `Đ` đứng sau `Z`).

**Chạy tay tiêu chí 2:**

| Suất (thứ tự lên lịch) | Khóa `(-ghế, giờ, phòng)` | Vị trí sau khi xếp |
|---|---|---|
| S01 | `(-42, "19:30", 3)` | 5 |
| S02 | `(-120, "09:15", 1)` | 1 |
| S03 | `(-42, "09:15", 2)` | 3 |
| S04 | `(0, "21:50", 1)` | 6 |
| S05 | `(-80, "14:00", 2)` | 2 |
| S06 | `(-42, "19:30", 1)` | 4 |

1. So phần đầu: `-120 < -80 < -42 < 0`, nên `S02`, `S05`, nhóm 42 ghế, `S04`.
2. Trong nhóm 42 ghế so giờ: `S03` (09:15) trước `S01`, `S06` (19:30).
3. `S01`, `S06` cùng giờ nên so phòng: `S06` (1) trước `S01` (3).

Kết quả: `S02, S05, S03, S06, S01, S04`, khớp màn hình mẫu.

## 4. Vì sao reverse=True sai

`reverse=True` đảo chiều so sánh của **cả tuple**, không riêng số ghế. Với khóa `(ghế, giờ, phòng)`, ghế giảm dần đúng ý muốn, nhưng giờ và phòng cũng thành giảm dần.

| | Nhóm 42 ghế | Toàn bộ |
|---|---|---|
| Đúng: `(-ghế, giờ, phòng)` | `S03` 09:15 P2, `S06` 19:30 P1, `S01` 19:30 P3 | `S02, S05, S03, S06, S01, S04` |
| Sai: `(ghế, giờ, phòng)` + `reverse=True` | `S01` 19:30 P3, `S06` 19:30 P1, `S03` 09:15 P2 | `S02, S05, S01, S06, S03, S04` |

Nhóm 42 ghế bị ngược hoàn toàn: suất muộn hiện trước suất sớm, phòng 3 trước phòng 1. Cách sửa là chỉ đổi dấu phần cần giảm dần.

## 5. Big-O, sorted và list.sort()

Với n suất, `sort_shows` gồm:

- Tạo khóa: mỗi suất gọi hàm khóa đúng một lần, O(n).
- Xếp bằng Timsort: O(n log n) phép so sánh trong trường hợp xấu nhất, O(n) khi dữ liệu đã xếp sẵn. Mỗi lần so tối đa 3 phần tử của tuple nên coi là O(1).
- Bộ nhớ: O(n) cho list mới và các khóa.

Tổng: **O(n log n)** thời gian, **O(n)** bộ nhớ. Với n = 20.000, n·log₂n ≈ 286.000 phép so sánh, nằm trong giới hạn 2 giây.

| | `sorted(shows, key=...)` | `shows.sort(key=...)` |
|---|---|---|
| Kết quả | trả list **mới** | trả `None` |
| Lịch gốc | giữ nguyên | bị xếp lại tại chỗ |

`sorted` nhận mọi iterable, chép các phần tử sang list mới rồi xếp list đó. `list.sort()` thay đổi chính list đang có; Python cho nó trả `None` để nhắc rằng hàm sửa tại chỗ, tránh nhầm là có bản mới. Vì vậy viết `rows = shows.sort()` thì `rows` là `None` và lịch gốc mất thứ tự lên lịch (Bẫy 3).

List mới chỉ chép tham chiếu tới các suất, không chép từng suất. `sort_shows` và `still_open` chỉ đọc nên lịch gốc an toàn; chỉ `book` chủ ý sửa số ghế.
