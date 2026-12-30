# Phân tích và thiết kế: bảng thi đua tài xế

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| --- | --- | --- | --- |
| `valid_drivers(drivers)` | `drivers`: `list[tuple[str, str, int, int \| float]]` (`(mã, tên, số chuyến, điểm)`) | Bộ `(good, skipped)` — `good` là danh sách bản ghi hợp lệ (không sửa `drivers` gốc), `skipped` là list thông báo bỏ qua | Điểm là `bool`, không phải số hoặc ngoài `[0, 5]` → `"Bỏ qua <mã>: điểm <điểm>"`; số chuyến là `bool`, không phải `int` hoặc `< 0` → `"Bỏ qua <mã>: số chuyến <chuyến>"` |
| `rank_drivers(drivers, rule)` | `drivers`: danh sách tài xế, `rule`: `str` | `list[str]` mã tài xế hợp lệ đã xếp theo `rule` (`"thi đua"` hoặc `"danh bạ"`, chuẩn hóa bằng `strip().lower()`) | `rule` không hợp lệ → ném `ValueError("Quy tắc không hợp lệ: <rule>")`; bản ghi lỗi tự động bị loại |
| `board(drivers, rule, k)` | `drivers`: danh sách tài xế, `rule`: `str`, `k`: `int` | `list[str]` gồm tối đa `k` dòng `"<i>. <mã> <tên> <điểm> điểm, <chuyến> chuyến"` nối tiếp với các dòng `skipped` | `rule` sai → `["Quy tắc không hợp lệ: <rule>"]`; `k <= 0` → chỉ trả về `skipped`; `k > len(good)` → trả toàn bộ `good` đã xếp + `skipped` |

## 2. Khóa cho quy tắc thi đua

Để người mới học dễ đọc và không dùng `sorted()`, `lambda` hay thư viện có sẵn, bài toán tự cài đặt thuật toán **Merge Sort** (`merge_sort` + `merge`) và truyền vào một hàm so sánh đơn giản `dung_truoc_thi_dua(a, b)`:

```python
def dung_truoc_thi_dua(a, b):
    # Mỗi tài xế có dạng: (mã, tên, số_chuyến, điểm)
    if a[3] != b[3]:
        return a[3] > b[3]   # Điểm cao hơn đứng trước
    if a[2] != b[2]:
        return a[2] > b[2]   # Bằng điểm thì nhiều chuyến hơn đứng trước
    return a[0] <= b[0]      # Bằng cả hai thì mã nhỏ hơn đứng trước (ổn định)
```

- Tiêu chí 1: **điểm đánh giá giảm dần** (`a[3] > b[3]`).
- Tiêu chí 2: **số chuyến giảm dần** (`a[2] > b[2]`).
- Tiêu chí 3: **mã tài xế tăng dần** (`a[0] <= b[0]`). Dùng `<=` để khi `a` và `b` bằng nhau trong hàm `merge`, phần tử bên trái luôn được lấy trước — giúp giữ **tính ổn định (stable)**.

## 3. Danh bạ bằng hai lượt

Nhờ tự cài đặt `merge_sort` theo hướng **ổn định** (trong `merge`, khi `ham_so_sanh(left[i], right[j])` là `True` thì ưu tiên lấy `left[i]`), quy tắc `"danh bạ"` (**tên giảm dần**, cùng tên thì **mã tăng dần**) được giải bằng hai lượt rõ ràng từ tiêu chí phụ đến tiêu chí chính:

| Lượt | Khóa (hàm so sánh) | Thứ tự sau lượt (trên `DRIVERS`) |
| --- | --- | --- |
| 1 (khóa phụ) | `dung_truoc_theo_ma`: `a[0] <= b[0]` (mã tăng dần) | `[TX098 (Hưng), TX117 (Khang), TX150 (Minh), TX204 (Minh), TX221 (Tâm), TX309 (Long)]` |
| 2 (khóa chính) | `dung_truoc_theo_ten_giam`: `a[1] >= b[1]` (tên giảm dần, ổn định) | `[TX221 (Tâm), TX150 (Minh), TX204 (Minh), TX309 (Long), TX117 (Khang), TX098 (Hưng)]` |

Ở lượt 2, hai tài xế trùng tên `"Minh"` giữ nguyên thứ tự tương đối từ lượt 1 (`TX150` vẫn đứng trước `TX204`).

## 4. Giải thuật board và lưu đồ

Các bước của `board(drivers, rule, k)`:
1. Chuẩn hóa `rule` bằng `chuan_hoa_quy_tac(rule)` (`strip()` rồi `lower()`).
2. Nếu `rule_norm` khác `"thi đua"` và khác `"danh bạ"` → trả `["Quy tắc không hợp lệ: " + rule_clean]`.
3. Gọi `good, skipped = valid_drivers(drivers)` để tách bản ghi hợp lệ và danh sách thông báo bỏ qua (dùng `type(...) == int / float` để loại cả `True`/`False`).
4. Gọi `ranked = sap_xep_tai_xe(good, rule_norm)` chạy `merge_sort` tự viết trên bản sao mới (không sửa dữ liệu gốc).
5. Nếu `k > 0`, duyệt `i` từ `0` đến `min(k, len(ranked)) - 1` để tạo các dòng `"<i+1>. <mã> <tên> <điểm> điểm, <chuyến> chuyến"`.
6. Dùng vòng lặp `for` nối thêm từng dòng trong `skipped` vào cuối danh sách kết quả và trả về.

```text
[Bắt đầu board(drivers, rule, k)]
               │
               ▼
  rule_clean, rule_norm = chuan_hoa_quy_tac(rule)
               │
      (Sai) ───┴───► Trả ["Quy tắc không hợp lệ: <rule_clean>"]
               │ (Đúng)
               ▼
  good, skipped = valid_drivers(drivers)
               │
               ▼
  ranked = sap_xep_tai_xe(good, rule_norm)   (Merge Sort tự viết)
               │
               ▼
  Nếu k > 0: duyệt i = 0..min(k, len(ranked))-1 tạo dòng xếp hạng
               │
               ▼
  Nối các dòng skipped bằng vòng lặp for ──► Trả kết quả
```

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
| --- | --- | --- |
| `rank_drivers(DRIVERS, "thi đua")` | `["TX098", "TX117", "TX150", "TX204", "TX309", "TX221"]` | `test_thi_dua_ba_tieu_chi` PASSED |
| `rank_drivers(DRIVERS, "danh bạ")` | `["TX221", "TX150", "TX204", "TX309", "TX117", "TX098"]` | `test_danh_ba_ten_giam_cung_ten_ma_tang` PASSED |
| `board(DRIVERS, " THI ĐUA ", 2)` và quy tắc `"doanh thu"` | 2 dòng đầu chuẩn định dạng; báo `"Quy tắc không hợp lệ: doanh thu"` | `test_dong_hien_thi_va_quy_tac_sai` PASSED |
| Thêm `TX999` (điểm `5.5`), `TX888` (chuyến `-2`); `k = 0`, `k = 99` | Bỏ qua 2 dòng lỗi; `k = 0` trả `skipped`; `k = 99` trả `8` dòng | `test_ban_ghi_loi_va_k_bien` PASSED |
| Gọi `rank_drivers` và `board` trên `data = list(DRIVERS)` | `data == DRIVERS` (không sửa đầu vào) | `test_khong_sua_dau_vao` PASSED |
| `5.000` tài xế ngẫu nhiên, quy tắc `"danh bạ"` | Xong `< 1s`, khớp khóa chuẩn | `test_5000_tai_xe` PASSED (cả 6 test `pytest` chạy trong `0.19s`) |

## 6. Độ phức tạp

Gọi $n$ là số bản ghi đầu vào và $m \le n$ là số bản ghi hợp lệ:

| Hàm | Thời gian | Bộ nhớ phụ |
| --- | --- | --- |
| `valid_drivers(drivers)` | $O(n)$ | $O(n)$ (lưu `good` và `skipped`) |
| `merge(left, right, ham_so_sanh)` | $O(|left| + |right|)$ | $O(|left| + |right|)$ |
| `merge_sort(ds, ham_so_sanh)` | $O(m \log m)$ | $O(m)$ (tạo danh sách trộn mới ở mỗi tầng đệ quy) |
| `rank_drivers(drivers, rule)` | $O(n + m \log m) = O(n \log n)$ (Merge Sort 1 hoặc 2 lượt) | $O(n)$ |
| `board(drivers, rule, k)` | $O(n \log n)$ | $O(n)$ |
