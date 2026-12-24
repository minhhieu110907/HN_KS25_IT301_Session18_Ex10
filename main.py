"""Chương trình menu dòng lệnh báo cáo bán chạy FPT Shop. Chạy: python main.py"""
from ban_chay import make_sales, sales_report, add_sale, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== FPT SHOP - MẪU MÁY BÁN CHẠY =====")
    print("1. Xem báo cáo bán chạy")
    print("2. Thêm dòng bán")
    print("3. Đo bản cũ và bản mới")
    print("4. Thoát")


def _report_menu(sales):
    """Chức năng 1: xem báo cáo mẫu máy bán chạy."""
    lines = sales_report(sales)
    if not lines:
        print("Chưa có dòng bán")
        return
    for line in lines:
        print(line)


def _add_menu(sales):
    """Chức năng 2: thêm dòng bán mới."""
    model = input("Mã mẫu máy: ")
    qty = input("Số lượng: ")
    idx = add_sale(sales, model, qty)
    print(f"Đã thêm dòng {idx}")


def _benchmark_menu():
    """Chức năng 3: đo so sánh bản cũ và bản mới."""
    rows = benchmark(SIZES)
    print("n | bản cũ (ms) | bản mới (ms)")
    for n, ms_slow, ms_fast in rows:
        print(f"{n} | {ms_slow:.1f} | {ms_fast:.1f}")


def main():
    """Vòng lặp menu dùng sales_report (bản mới)."""
    sales = make_sales()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-4): ").strip()
        if choice == "1":
            _report_menu(sales)
        elif choice == "2":
            _add_menu(sales)
        elif choice == "3":
            _benchmark_menu()
        elif choice == "4":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()
