"""Báo cáo mẫu máy bán chạy của FPT Shop: viết lại hàm cũ chậm, giữ nguyên kết quả."""
import random
import timeit


def make_sales():
    """Có sẵn. Dữ liệu mẫu: các dòng bán (mã mẫu máy, số lượng dạng chữ) theo thứ tự hóa đơn."""
    return [("IP15-128", "2"), ("SS-A55", "1"), ("ip15-128", "1"), ("RN13", "x"), ("SS-A55", "2"),
            ("", "1"), ("OPPO-A3", "3"), ("RN13", "0"), ("RN13", "1")]


def slow_report(sales):
    """Có sẵn. Bản cũ (đúng nhưng chậm): dòng báo cáo theo số máy giảm dần, cùng số theo mã; rồi các dòng bỏ qua."""
    units, skipped = [], []
    for k, (model, qty) in enumerate(sales, 1):
        m, q = model.strip().upper(), qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            units.extend([m] * int(q))  # mỗi máy bán ra là một phần tử
    rows = []
    for m in units:
        if all(r[0] != m for r in rows):
            rows.append([m, units.count(m)])  # đếm lại cả list cho mỗi mẫu máy
    for i in range(len(rows) - 1):  # Bubble sort không có cờ
        for j in range(len(rows) - 1 - i):
            a, b = rows[j], rows[j + 1]
            if (-a[1], a[0]) > (-b[1], b[0]):
                rows[j], rows[j + 1] = b, a
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(rows, 1)] + skipped


def _merge_sort_rows(rows):
    """Sắp xếp trộn theo (-số_máy, mã_mẫu) tăng dần trong O(m log m), không dùng sort()/sorted()."""
    if len(rows) <= 1:
        return rows
    mid = len(rows) // 2
    left = _merge_sort_rows(rows[:mid])
    right = _merge_sort_rows(rows[mid:])

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        a, b = left[i], right[j]
        if (-a[1], a[0]) <= (-b[1], b[0]):
            merged.append(a)
            i += 1
        else:
            merged.append(b)
            j += 1
    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])
    return merged


def sales_report(sales):
    """Bản mới: cùng kết quả với slow_report trên mọi đầu vào, nhanh hơn nhiều."""
    # Cộng dồn trực tiếp số máy theo mẫu bằng dict trong 1 lượt duyệt O(n)
    counts = {}
    skipped = []
    for k, (model, qty) in enumerate(sales, 1):
        m, q = model.strip().upper(), qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            counts[m] = counts.get(m, 0) + int(q)

    rows = _merge_sort_rows([[m, c] for m, c in counts.items()])
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(rows, 1)] + skipped


def add_sale(sales, model, qty):
    """Có sẵn. Thêm một dòng bán (chưa kiểm tra, báo cáo sẽ kiểm tra); trả số dòng."""
    sales.append((model, qty))
    return len(sales)


def benchmark(sizes=(500, 1000, 2000)):
    """Mỗi n một dòng (n, ms bản cũ, ms bản mới): n dòng bán ngẫu nhiên của 50 mẫu máy (hạt giống 10)."""
    results = []
    for n in sizes:
        rng = random.Random(10)
        data = [(f"M{rng.randint(0, 49):02d}", str(rng.randint(1, 5))) for _ in range(n)]
        ms_slow = timeit.timeit(lambda: slow_report(data), number=1) * 1000
        ms_fast = timeit.timeit(lambda: sales_report(data), number=1) * 1000
        results.append((n, ms_slow, ms_fast))
    return results
