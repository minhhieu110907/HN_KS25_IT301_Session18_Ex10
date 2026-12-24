# Phân tích và thiết kế: báo cáo bán chạy FPT Shop

## 1. Input / Output

- **Input**:
  - Danh sách các giao dịch bán hàng `rows`, mỗi phần tử là một tuple `(ma_sp, so_luong)` với `ma_sp` là mã sản phẩm (chuỗi, ví dụ `"IP15-128"`) và `so_luong` là số lượng bán trong giao dịch đó (số nguyên dương).
  - Tham số `top_k` (số nguyên dương, mặc định `5` trên CLI) xác định số lượng sản phẩm bán chạy nhất cần lấy.
- **Output**:
  - Danh sách tối đa `top_k` tuple `(ma_sp, tong_so_luong)` được sắp xếp theo quy tắc: `tong_so_luong` giảm dần; nếu `tong_so_luong` bằng nhau thì `ma_sp` tăng dần theo thứ tự từ điển (A-Z).

## 2. Luồng chương trình

1. Khởi tạo dữ liệu mẫu hoặc nhập giao dịch mới từ CLI `main.py`.
2. Khi người dùng yêu cầu xem báo cáo bán chạy, gọi `sales_report(rows, top_k)` trong `ban_chay.py`.
3. `sales_report` gom nhóm `rows` bằng bảng băm (`dict`) để tính tổng số lượng bán của từng mã sản phẩm, chuyển thành danh sách `(ma_sp, tong_so_luong)`, rồi sắp xếp bằng Merge Sort tự cài đặt (`_merge_sort_rows`) và trả về `top_k` phần tử đầu.
4. Khi người dùng chọn benchmark, gọi `benchmark((500, 1000, 2000))` để đo thời gian thực thi của `slow_report` và `sales_report` bằng `time.perf_counter()`.

## 3. Vì sao slow_report chậm

Trong `ban_chay.py`, hàm có sẵn `slow_report(rows, top_k)` chậm vì các nguyên nhân sau:
1. **Phát sinh mảng `units` khổng lồ**: Với mỗi cặp `(ma, qty)`, hàm nhân bản mã sản phẩm thành `qty` phần tử (`units.extend([ma] * qty)`). Nếu một dòng bán 1.000 máy thì mảng `units` phình ra 1.000 phần tử, gây tốn bộ nhớ $O(U)$ với $U = \sum \text{qty}$ thay vì $O(N)$ theo số dòng.
2. **Đếm bằng `.count()` lồng trong vòng lặp**: Với mỗi mã duy nhất trong $M$ mã sản phẩm, hàm gọi `units.count(ma)`. Mỗi lần `.count()` duyệt toàn bộ mảng `units` kích thước $U$, nên bước đếm tốn $O(M \cdot U)$. Nếu số lượng bán mỗi dòng lớn hoặc số dòng nhiều, $M \cdot U$ tăng vọt rất nhanh.
3. **Sắp xếp nổi bọt $O(M^2)$**: Bước sắp xếp `pairs` dùng Bubble Sort với độ phức tạp $O(M^2)$.
4. Tổng thể, `slow_report` tốn $O(M \cdot U + M^2)$ thời gian và $O(U)$ bộ nhớ phụ.

## 4. Thiết kế sales_report và vì sao cùng kết quả

### Thiết kế `sales_report(rows, top_k)`
1. **Gom tổng bằng `dict` (bảng băm)**: Duyệt `rows` đúng 1 lần, cộng dồn `tong[ma] = tong.get(ma, 0) + qty`. Chi phí thời gian là $O(N)$ với $N$ là số dòng giao dịch, bộ nhớ phụ là $O(M)$ với $M$ là số mã sản phẩm khác nhau ($M \le N$).
2. **Sắp xếp bằng Merge Sort tự cài đặt (`_merge_sort_rows`)**: Chuyển `tong.items()` thành danh sách các cặp `(ma, qty)` rồi sắp xếp bằng Merge Sort (chia đôi đệ quy và trộn hai nửa).
   - Quy tắc so sánh khi trộn hai phần tử `a = (ma_a, qty_a)` và `b = (ma_b, qty_b)`: `a` đứng trước `b` khi `qty_a > qty_b`, hoặc `qty_a == qty_b and ma_a <= ma_b`.
   - Chi phí sắp xếp: $O(M \log M)$ trong mọi trường hợp (tốt nhất, trung bình, xấu nhất), bộ nhớ phụ $O(M)$.
3. **Cắt `top_k`**: Trả về `sorted_pairs[:top_k]` (nếu `top_k <= 0` trả về `[]`).

### Vì sao cho cùng kết quả với `slow_report`
- Cả hai hàm đều tính tổng `qty` theo từng `ma` (trong `slow_report`, việc nhân bản `[ma] * qty` rồi `.count(ma)` cũng chính là phép cộng tổng `qty` của `ma` đó).
- Quy tắc sắp xếp hoàn toàn tương đương: `slow_report` đổi chỗ khi `qty` sau lớn hơn `qty` trước, hoặc `qty` bằng nhau mà `ma` sau nhỏ hơn `ma` trước theo thứ tự từ điển; `_merge_sort_rows` sử dụng đúng điều kiện này (`qty_a > qty_b` hoặc `qty_a == qty_b and ma_a <= ma_b`). Vì tập các cặp `(ma, tong_qty)` có khóa `ma` duy nhất nên thứ tự sau khi sắp là duy nhất.

## 5. Bảng số đo trên máy của bạn

Môi trường đo: Python 3.14.2 (AMD64) trên Windows, chạy `ban_chay.benchmark((500, 1000, 2000))`:

| Số dòng giao dịch ($n$) | `slow_report` (ms) | `sales_report` (ms) | Tỉ lệ (`slow / sales`) |
| :---: | :---: | :---: | :---: |
| 500 | 8.01 | 0.58 | ~13.8x |
| 1000 | 15.29 | 0.89 | ~17.2x |
| 2000 | 31.35 | 1.51 | ~20.8x |

Nhận xét: `slow_report` tăng nhanh theo số lượng đơn vị bán ra và số mã sản phẩm, trong khi `sales_report` giữ tốc độ rất thấp (~1.5 ms cho 2000 dòng) nhờ gom tổng một lượt $O(N)$ và sắp xếp $O(M \log M)$.

## 6. Nghiên cứu mở rộng: collections.Counter

### Quy tắc xử lý khi bằng số lượng của `Counter.most_common()`
Theo tài liệu chính thức của Python (`collections.Counter.most_common`), khi hai phần tử có số lượng (count) bằng nhau, `most_common()` **giữ nguyên thứ tự xuất hiện đầu tiên** (*"Elements with equal counts are ordered in the order first encountered"*), **không** tự động sắp xếp tăng dần theo tên mã sản phẩm.
- Nguồn tham khảo: [Python Standard Library - collections.Counter.most_common](https://docs.python.org/3/library/collections.html#collections.Counter.most_common).

### Kiểm chứng thực tế bằng `nghien_cuu.py`
Chạy `python nghien_cuu.py` trên dữ liệu mẫu có 3 mã cùng tổng số lượng `3` (`IP15-128`, `SS-A55`, `OPPO-A3`) cho kết quả:
- `most_common()` thô trả về: `[('IP15-128', 3), ('SS-A55', 3), ('OPPO-A3', 3), ('RN13', 1)]` (giữ thứ tự xuất hiện đầu tiên, `'SS-A55'` đứng trước `'OPPO-A3'`, lệch với quy tắc A-Z).
- Sau khi bổ sung bước sắp xếp phụ `key=lambda x: (-x[1], x[0])` trong `counter_report`, kết quả khớp hoàn toàn với `slow_report` (`Khớp slow_report trên mẫu: True`).
- Đo hiệu năng trên dữ liệu lớn `200.000 dòng`:
  - `sales_report`: `45.9 ms`
  - `counter_report`: `63.1 ms`
  - Cả hai đều chạy rất nhanh (< 0.1 giây) với 200.000 dòng; `sales_report` dùng `dict` thuần + `_merge_sort_rows` không cần khởi tạo lớp `Counter` nên nhanh hơn nhẹ trong bài đo này, còn `counter_report` ngắn gọn hơn nhưng vẫn bắt buộc phải sắp xếp lại để đảm bảo thứ tự A-Z khi đồng hạng.
