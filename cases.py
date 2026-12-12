"""Đầu vào các ca kiểm thử chuẩn (SPEC.md, mục Tiêu chí nghiệm thu).
Dùng chung cho `build.py --test` (nạp vào sheet) và `test_oracle.py` (kiểm oracle).
Hồ sơ chuẩn: thu nhập 15 triệu, ngày lương 10. Mỗi dòng theo thứ tự cột B–K của sheet 'Khoản nợ':
(loai, ben_cho_vay, ten, so_tien_nhan, so_ky, tien_moi_ky, ngay_den_han, muc_dich, ky_da_tra, dang_tre_han)"""

INCOME, PAYDAY = 15e6, 10
TCTD = "Tổ chức tín dụng/Công ty tài chính"


def row(loai, P, n, pay, ben=TCTD, ten="x", due=20, muc="Mua sắm", paid=0, late="Không"):
    return (loai, ben, ten, P, n, pay, due, muc, paid, late)


T01 = [row("Trả góp", 6e6, 6, 1e6, ten="a"),
       row("Trả góp", 9e6, 6, 1.5e6, ten="b"),
       row("Thẻ tín dụng", 15e6, 6, 2.5e6, ten="c", muc="Sinh hoạt")]

CASES = {
    "T01": T01,
    "T02": T01 + [row("Trả góp", 18e6, 6, 3e6, ten="d")],
    "T03": [row("App vay", 1.2e6, 6, 230000, muc="Sinh hoạt")],
    "T04": [row("Trả góp", 3e6, 6, 550000)],
    "T05": [row("Vay người quen", 2e6, 3, 700000, ben="Cá nhân", muc="Khẩn cấp")],
    "T06": [row("Mua trước trả sau", 1.2e6, 6, 200000)],
    "T07": [row("Mua trước trả sau", 2.4e6, 6, 400000, ten=f"x{i}") for i in range(5)],
    "T08": [row("Trả góp", 4.8e6, 6, 800000, ten=t, due=d) for t, d in (("a", 3), ("b", 4), ("c", 5))],
    "T09": [row("App vay", 3e6, 3, 1e6, muc="Trả khoản khác")],
    # T11: tổng phải trả 2,4tr < số tiền nhận 3tr → phải bị chặn
    "T11": [row("App vay", 3e6, 6, 400000, muc="Sinh hoạt")],
    # T12: trả một lần, nhận 1tr trả 1,1tr sau 1 tháng
    "T12": [row("App vay", 1e6, 1, 1.1e6, muc="Khẩn cấp")],
}



def card(B, L, P, ten="the", due=20, late="Không"):
    """Thẻ tín dụng dư nợ (D12), thứ tự cột B–G sheet 'Thẻ tín dụng': (ten, du_no, tien_lai, tra_moi_thang, ngay_den_han, dang_tre_han)"""
    return (ten, B, L, P, due, late)


CARDS = {  # T14–T16 (D12, 4.0.0): không có khoản trả góp, chỉ thẻ
    "T14": [card(20e6, 500000, 1e6)],      # lãi 2,5%/tháng, trả 1tr → 29 tháng
    "T15": [card(20e6, 500000, 500000)],   # trả đúng bằng lãi → không bao giờ hết
    "T16": [card(20e6, 0, 5e6)],           # không lãi → 4 tháng
}

# T10: khoản dự định mua trên nền dữ liệu T01 (kiểm tra trước khi mua, không lưu)
T10_NEW = row("Trả góp", 12e6, 6, 2e6, ten="du dinh")

# Khảo sát V0, S09 (ẩn danh, chỉ giữ số; giá trị danh mục nguyên văn từ khảo sát — cần oracle.normalize). Hồi quy L18.
S09_INCOME, S09_PAYDAY = 11.5e6, 5
S09_RAW = [row("Vay tiêu dùng", 25e6, 18, 1.85e6, due=15, muc="Sinh hoạt", paid=7),
           row("Vay cá nhân / người quen", 6e6, 4, 1.65e6, ben="Cá nhân / Người quen", due=25, muc="Trả nợ khoản khác", paid=1),
           row("Trả góp", 3e6, 6, 560000, ben="Ví điện tử / BNPL", muc="Mua sắm", paid=2)]
