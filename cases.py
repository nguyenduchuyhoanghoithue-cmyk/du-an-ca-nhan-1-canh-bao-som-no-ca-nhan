"""Đầu vào các ca kiểm thử chuẩn (SPEC.md, mục Tiêu chí nghiệm thu).
Dùng chung cho `build.py --test` (nạp vào sheet) và `test_oracle.py` (kiểm oracle).
Hồ sơ chuẩn: thu nhập 15 triệu, ngày lương 10. Mỗi dòng theo thứ tự cột B–K của sheet 'Khoản nợ':
(loai, ben_cho_vay, ten, so_tien_nhan, so_ky, tien_moi_ky, ngay_den_han, muc_dich, ky_da_tra, dang_tre_han[, kieu_tra])
kieu_tra (D15, 5.0.0) ghi ở cột T của sheet; bỏ trống = Trả đều."""

INCOME, PAYDAY = 15e6, 10
TCTD = "Tổ chức tín dụng/Công ty tài chính"
GOC_CUOI = "Trả lãi, gốc cuối kỳ"  # D15


def row(loai, P, n, pay, ben=TCTD, ten="x", due=20, muc="Mua sắm", paid=0, late="Không", kieu=None):
    r = (loai, ben, ten, P, n, pay, due, muc, paid, late)
    return r if kieu is None else r + (kieu,)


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
    # D15 (5.0.0): trả lãi hằng tháng, gốc cuối kỳ (L34, khoản vay người quen)
    "T18": [row("Vay người quen", 5e6, 12, 800000, ben="Cá nhân", muc="Khẩn cấp", kieu=GOC_CUOI)],
    "T19": [row("Vay người quen", 5e6, 12, 800000, ben="Cá nhân", muc="Khẩn cấp", paid=11, kieu=GOC_CUOI)],
    "T20": [row("Vay tiêu dùng", 5e6, 2, 100000, muc="Sinh hoạt", kieu=GOC_CUOI)],
    "T21": [row("Vay người quen", 5e6, 12, 800000, ben="Cá nhân", muc="Khẩn cấp", kieu="gốc cuối")],
}



def card(B, L, P, ten="the", due=20, late="Không"):
    """Thẻ tín dụng dư nợ (D12), thứ tự cột B–G sheet 'Thẻ tín dụng': (ten, du_no, tien_lai, tra_moi_thang, ngay_den_han, dang_tre_han)"""
    return (ten, B, L, P, due, late)


CARDS = {  # T14–T16 (D12, 4.0.0): không có khoản trả góp, chỉ thẻ
    "T14": [card(20e6, 500000, 1e6)],      # lãi 2,5%/tháng, trả 1tr → 29 tháng
    "T15": [card(20e6, 500000, 500000)],   # trả đúng bằng lãi → không bao giờ hết
    "T16": [card(20e6, 0, 5e6)],           # không lãi → 4 tháng
}

# Ca biên do engine V1 phát hiện golden chưa khóa (L25–L27, 13/12/2026): (thu nhập, khoản, thẻ, ngưỡng người dùng)
BIEN = {
    "L26 R02 tổng còn trả đúng 1 tháng thu nhập": (INCOME, [row("Mua trước trả sau", 5e6, 10, 500000, ten=f"n{i}") for i in range(3)], [], None),
    "L26 R09 thẻ đúng 24 tháng": (INCOME, [], [card(24e6, 0, 1e6)], None),
    "L26 R09 thẻ 24 tháng, ngưỡng 23": (INCOME, [], [card(24e6, 0, 1e6)], {"the_so_thang_vang": 23}),
    "L26 làm tròn DSR 37,5%": (16e6, [row("Trả góp", 36e6, 6, 6e6)], [], None),  # 0,375 biểu diễn đúng trong nhị phân
    "L25 2 thẻ: 1 không trả hết + 1 trả 30 tháng": (INCOME, [], [card(20e6, 500000, 500000), card(30e6, 0, 1e6, ten="t2")], None),
    # R04: không có số tiền nguyên cho APR đúng 20% → cặp kề biên hẹp nhất (cách 1 đồng/kỳ), khóa vị trí biên, không phân biệt > với ≥
    "L26 R04 kề dưới 20% (6×175.710)": (INCOME, [row("Vay người quen", 1e6, 6, 175710, ben="Cá nhân", muc="Sinh hoạt")], [], None),
    "L26 R04 kề trên 20% (6×175.711)": (INCOME, [row("Vay người quen", 1e6, 6, 175711, ben="Cá nhân", muc="Sinh hoạt")], [], None),
    "D15 kỳ cuối sát lương (R05 tính cả gốc)": (INCOME, [row("Vay người quen", 5e6, 12, 800000, ben="Cá nhân", due=5, paid=11, kieu=GOC_CUOI)], [], None),
    "D15 khoản nhỏ gốc cuối (R02 còn trả gồm gốc)": (INCOME, [row("Vay người quen", 20e6, 12, 300000, ben="Cá nhân", kieu=GOC_CUOI)], [], None),
    "D15 Trả đều ghi rõ = bỏ trống": (INCOME, [row("Trả góp", 3e6, 6, 550000, kieu="Trả đều")], [], None),
    "L27 4 khoản nhỏ + thẻ trả 500k": (INCOME, [row("Mua trước trả sau", 2.4e6, 6, 400000, ten=f"x{i}") for i in range(4)], [card(10e6, 0, 500000)], None),
}

# T10: khoản dự định mua trên nền dữ liệu T01 (kiểm tra trước khi mua, không lưu)
T10_NEW = row("Trả góp", 12e6, 6, 2e6, ten="du dinh")

# Khảo sát V0, S09 (ẩn danh, chỉ giữ số; giá trị danh mục nguyên văn từ khảo sát — cần oracle.normalize). Hồi quy L18.
S09_INCOME, S09_PAYDAY = 11.5e6, 5
S09_RAW = [row("Vay tiêu dùng", 25e6, 18, 1.85e6, due=15, muc="Sinh hoạt", paid=7),
           row("Vay cá nhân / người quen", 6e6, 4, 1.65e6, ben="Cá nhân / Người quen", due=25, muc="Trả nợ khoản khác", paid=1),
           row("Trả góp", 3e6, 6, 560000, ben="Ví điện tử / BNPL", muc="Mua sắm", paid=2)]


def doi_chieu(data="data.xlsx"):
    """Bộ ca đối chiếu dùng chung cho verify_sheet.py (sheet) và gen_golden.py (engine V1).
    Mỗi ca: (mã, thu nhập, ngày lương, khoản, mức tổng mong đợi nếu bị chặn, ngưỡng người dùng, thẻ)."""
    from oracle import normalize
    # (mã, thu nhập, ngày lương, các dòng, mức tổng mong đợi nếu oracle không tính được, ngưỡng người dùng)
    cases = [(k, INCOME, PAYDAY, v, None) for k, v in CASES.items()]
    t01_no_name = [r[:2] + (None,) + r[3:] for r in CASES["T01"]]
    cases += [
        ("L01 thiếu tên vẫn tính", INCOME, PAYDAY, t01_no_name, None),
        ("L02 thu nhập trống", None, PAYDAY, CASES["T01"], "Chưa nhập thu nhập"),
        ("L03 thiếu ngày đến hạn", INCOME, PAYDAY, [CASES["T04"][0][:6] + (None,) + CASES["T04"][0][7:]], "Kiểm tra lại dữ liệu"),
        ("Khoản đã trả xong", INCOME, PAYDAY, [row("App vay", 3e6, 3, 1e6, muc="Trả khoản khác", paid=3, late="Có")], None),
        ("Không có nợ", INCOME, PAYDAY, [], None),
        ("L18 bên cho vay ngoài danh mục", INCOME, PAYDAY, [row("Trả góp", 3e6, 6, 550000, ben="Ngân hàng X")], "Kiểm tra lại dữ liệu"),
        ("L18 S09 thô (chưa chuẩn hóa)", S09_INCOME, S09_PAYDAY, S09_RAW, "Kiểm tra lại dữ liệu"),
        ("D06 S09 đã chuẩn hóa", S09_INCOME, S09_PAYDAY, normalize(S09_RAW), None),
        ("D06 Ngân hàng lãi cao", INCOME, PAYDAY, [row("Vay ngân hàng", 1.2e6, 6, 230000, ben="Ngân hàng")], None),
        ("D06 Ví điện tử / BNPL", INCOME, PAYDAY, [row("Mua trước trả sau", 3e6, 6, 550000, ben="Ví điện tử / BNPL", muc="Học tập / Công việc")], None),
        ("L18 trễ hạn ghi thường", INCOME, PAYDAY, [row("Trả góp", 3e6, 6, 550000, late="có")], "Kiểm tra lại dữ liệu"),
    ]
    T04, T09 = CASES["T04"], CASES["T09"]
    cases += [  # D07/D08 (3.0.0)
        ("D08 DSR đúng 40% → Cam", INCOME, PAYDAY, [row("Trả góp", 36e6, 6, 6e6)], None),
        ("D08 dồn hạn 25% → Cam", INCOME, PAYDAY, [row("Trả góp", 7.5e6, 6, 1.25e6, due=d) for d in (3, 4, 5)], None),
        ("D08 R02 đủ 2 điều kiện → Cam", INCOME, PAYDAY, [row("Mua trước trả sau", 3.6e6, 4, 900000) for _ in range(5)], None),
        ("D08 Cam + Đỏ", INCOME, PAYDAY, T04 + T09, None),
        ("D07 DSR Vàng tự đặt 35%", INCOME, PAYDAY, CASES["T01"], None, {"dsr_vang": 0.35}),
        ("D07 R03 tự đặt 30%, R04 khóa", INCOME, PAYDAY, [row("Vay người quen", 2e6, 3, 693000, ben="Cá nhân")], None, {"apr_vang": 0.30}),
        ("D07 khoản nhỏ 6 + số ngày 3", INCOME, PAYDAY, CASES["T07"] + CASES["T08"], None, {"khoan_nho_so_khoan": 6, "don_han_so_ngay": 3}),
        ("D07 khoản nhỏ dưới 300k", INCOME, PAYDAY, CASES["T07"], None, {"khoan_nho_tien_ky": 300000}),
        ("D07 ngưỡng khóa bị sửa", INCOME, PAYDAY, CASES["T01"], "Kiểm tra lại ngưỡng", {"apr_tran_dan_su": 0.3}),
        ("D07 ngoài khoảng", INCOME, PAYDAY, CASES["T01"], "Kiểm tra lại ngưỡng", {"dsr_do": 0.7}),
        ("D07 sai thứ tự", INCOME, PAYDAY, CASES["T01"], "Kiểm tra lại ngưỡng", {"dsr_vang": 0.40}),
        ("D07 số ngày lẻ", INCOME, PAYDAY, CASES["T01"], "Kiểm tra lại ngưỡng", {"don_han_so_ngay": 5.5}),
    ]
    cases = [c if len(c) == 6 else c + (None,) for c in cases]
    cases = [c + (None,) for c in cases]  # thẻ tín dụng (D12)
    cases += [  # D12 (4.0.0): (mã, thu nhập, ngày lương, khoản, mức nếu bị chặn, ngưỡng, thẻ)
        *[(k, INCOME, PAYDAY, [], None, None, v) for k, v in CARDS.items()],
        ("D12 T14 ngưỡng tháng 36", INCOME, PAYDAY, [], None, {"the_so_thang_vang": 36}, CARDS["T14"]),
        ("D12 T14 ngưỡng tháng biên 60", INCOME, PAYDAY, [], None, {"the_so_thang_vang": 60}, CARDS["T14"]),
        ("D12 ngưỡng tháng 61", INCOME, PAYDAY, [], "Kiểm tra lại ngưỡng", {"the_so_thang_vang": 61}, CARDS["T14"]),
        ("D12 T01 + thẻ trễ, hạn sát lương", INCOME, PAYDAY, CASES["T01"], None, None, [card(20e6, 500000, 2e6, due=5, late="Có")]),
        ("D12 T04 + 2 thẻ", INCOME, PAYDAY, CASES["T04"], None, None, [card(30e6, 900000, 1.5e6, due=3), card(5e6, 0, 1e6, ten=None)]),
        ("D12 thẻ lãi cao 60%/năm", INCOME, PAYDAY, [], None, None, [card(10e6, 400000, 3e6)]),
        ("D12 thẻ thiếu tiền lãi (=0)", INCOME, PAYDAY, [], None, None, [card(10e6, None, 3e6)]),
        ("T17 lãi ≥ dư nợ", INCOME, PAYDAY, [], "Kiểm tra lại dữ liệu", None, [card(20e6, 20e6, 1e6)]),
        ("T17 trả 0", INCOME, PAYDAY, [], "Kiểm tra lại dữ liệu", None, [card(20e6, 500000, 0)]),
        ("T17 thiếu ngày", INCOME, PAYDAY, [], "Kiểm tra lại dữ liệu", None, [card(20e6, 500000, 1e6, due=None)]),
        ("T17 trễ hạn ghi thường", INCOME, PAYDAY, [], "Kiểm tra lại dữ liệu", None, [card(20e6, 500000, 1e6, late="có")]),
        ("T17 lãi âm", INCOME, PAYDAY, [], "Kiểm tra lại dữ liệu", None, [card(20e6, -1, 1e6)]),
    ]
    import openpyxl
    cases += [(k, inc, PAYDAY, rows, None, ng, cards) for k, (inc, rows, cards, ng) in BIEN.items()]
    wb = openpyxl.load_workbook(data, read_only=True)
    items = list(wb["Khoản nợ"].iter_rows(values_only=True))[1:]
    for p in list(wb["Hồ sơ"].iter_rows(values_only=True))[1:]:
        cases.append((p[0], p[2], p[3], [r[1:] for r in items if r[0] == p[0]], None, None, None))
    return cases


# D16 (5.1.0): thử sốc thu nhập, SPEC công thức 9 — (mã, khoản, thẻ, muc_soc, chi_thiet_yeu, tien_du_phong)
THU_SOC = [
    ("T22 sốc 20% trên T01", CASES["T01"], [], 0.2, None, None),
    ("T23 sốc 40% trên T01", CASES["T01"], [], 0.4, None, None),
    ("T24 sốc 100%, chi 4tr, dự phòng 20tr", CASES["T01"], [], 1.0, 4e6, 20e6),
    ("T25 sốc 40%, chi 6tr, dự phòng 15tr", CASES["T01"], [], 0.4, 6e6, 15e6),
    ("T26 sốc 100%, chi 4tr, dự phòng 60tr", CASES["T01"], [], 1.0, 4e6, 60e6),
    ("T27 sốc 70% trên T19", CASES["T19"], [], 0.7, None, None),
    ("T28 sốc 100% thẻ T15, dự phòng 2tr", [], CARDS["T15"], 1.0, None, 2e6),
    ("T28b thẻ T14, dự phòng 28,5tr", [], CARDS["T14"], 1.0, None, 28.5e6),
    ("T28b thẻ T14, dự phòng 30tr", [], CARDS["T14"], 1.0, None, 30e6),
    ("T28c quỹ về đúng 0 trong lịch nợ (dự phòng 18tr)", CASES["T01"], [], 1.0, 4e6, 18e6),  # khóa biên Q ≥ 0 trước tháng H
    # L35: sai số số thực — 1 − 0,9 = 0,0999…98 nên thu nhập sau sốc hụt 2e-10 đồng
    ("L35 sốc 54%, quỹ âm -2,8e-9 trong lịch nợ vẫn là 0", CASES["T01"], [], 0.54, 2e6, 3e5),          # đúng: 3 tháng
    ("L35 sốc 90%, Q/(−d) = 2,999…994 sau tháng H", [], [], 0.9, 1.6e6, 3e5),                     # đúng: 3 tháng
    ("L35 thẻ T16 trả hết sau 4 tháng rồi dư 0", [], CARDS["T16"], 1.0, None, 20e6),               # đúng: ∞
    ("T29 mức sốc 0", CASES["T01"], [], 0, None, None),
    ("T29 mức sốc 120%", CASES["T01"], [], 1.2, None, None),
    ("T29 dự phòng âm", CASES["T01"], [], 0.2, None, -1),
    ("T29 dữ liệu T11", CASES["T11"], [], 0.2, None, None),
]
