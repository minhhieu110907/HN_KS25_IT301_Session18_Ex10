"""Nghiên cứu mở rộng (AI-1): tìm hiểu collections.Counter và most_common cho báo cáo bán chạy."""
from collections import Counter
import random
import timeit
from ban_chay import make_sales, slow_report, sales_report


def counter_report(sales):
    """Dùng collections.Counter cộng dồn và sắp xếp lại theo (-số_máy, mã)."""
    counts = Counter()
    skipped = []
    for k, (model, qty) in enumerate(sales, 1):
        m, q = model.strip().upper(), qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            counts[m] += int(q)

    # most_common() giữ thứ tự chèn khi bằng số lượng, nên cần sort lại theo (-số, mã)
    rows = sorted(counts.most_common(), key=lambda pair: (-pair[1], pair[0]))
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(rows, 1)] + skipped


def main():
    sample = make_sales()
    c_raw = Counter({"IP15-128": 3, "SS-A55": 3, "OPPO-A3": 3, "RN13": 1})
    print("most_common() thô khi bằng số lượng:", c_raw.most_common())
    print("Khớp slow_report trên mẫu:", counter_report(sample) == slow_report(sample))

    rng = random.Random(101)
    big_data = [(f"M{rng.randint(0, 199):03d}", str(rng.randint(1, 50))) for _ in range(200_000)]
    assert counter_report(big_data) == sales_report(big_data)

    ms_sales = timeit.timeit(lambda: sales_report(big_data), number=3) / 3 * 1000
    ms_counter = timeit.timeit(lambda: counter_report(big_data), number=3) / 3 * 1000
    print(f"200.000 dòng | sales_report: {ms_sales:.1f} ms | counter_report: {ms_counter:.1f} ms")


if __name__ == "__main__":
    main()
