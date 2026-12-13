"""Oracle: tính lại chỉ số và cảnh báo theo đặc tả, độc lập với công thức sheet (và engine V1 sau này).
Chỉ dùng chung ngưỡng trong rules.json (D04); phần tính viết riêng.
Dòng khoản nợ theo thứ tự cột B–K của sheet 'Khoản nợ':
(loai, ben_cho_vay, ten, so_tien_nhan, so_ky, tien_moi_ky, ngay_den_han, muc_dich, ky_da_tra, dang_tre_han[, kieu_tra])
kieu_tra (D15, 5.0.0) tùy chọn: thiếu hoặc trống = Trả đều."""
import json, math, os

RULES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json"), encoding="utf-8"))
GOI_Y = RULES["nguong"]  # ngưỡng gợi ý = mặc định (D07)
ON = {k: v["ap_dung"] for k, v in RULES["quy_tac"].items()}
DM, NHOM, DONG_NGHIA = RULES["danh_muc"], RULES["nhom"], RULES["dong_nghia"]  # D06
TCTD = "Tổ chức tín dụng/Công ty tài chính"  # giá trị mặc định cho cases/gen; quy tắc dùng NHOM["tctd"]
WORST = {"Tắt": -1, **{m: i for i, m in enumerate(RULES["muc"])}}  # Xanh < Vàng < Cam < Đỏ (D08)
RULE_CODES = ["R01", "R02", "R03", "R04", "R05", "R07", "R08", "R09"]  # R06 chưa có trong V0


def kieu(r):
    """kieu_tra của dòng khoản (D15); None = Trả đều."""
    return r[10] if len(r) > 10 and r[10] not in (None, "") else None


def goc_cuoi(k):
    return k in NHOM["goc_cuoi_ky"]


def tien_ky_toi(r):
    """Tiền phải trả kỳ tới (công thức 8): gốc cuối kỳ còn đúng 1 kỳ thì cộng gốc."""
    return r[5] + (r[3] if goc_cuoi(kieu(r)) and r[4] - (r[8] or 0) == 1 else 0)


def con_phai_tra(r):
    return (r[4] - (r[8] or 0)) * r[5] + (r[3] if goc_cuoi(kieu(r)) else 0)


def normalize(rows):
    """Chỉ dùng khi nhập dữ liệu ngoài (khảo sát, file cũ): ánh xạ đồng nghĩa về giá trị chuẩn (D06).
    Giá trị không có trong bảng đồng nghĩa giữ nguyên để validate chặn — không đoán."""
    m = lambda v: DONG_NGHIA.get(v, v)
    return [(m(r[0]), m(r[1])) + tuple(r[2:7]) + (m(r[7]),) + tuple(r[8:]) for r in rows]


def validate(income, rows):
    """Chặn dữ liệu không hợp lệ trước khi tính (T11). Ném ValueError kèm lý do."""
    if not income or income <= 0:
        raise ValueError("Thu nhập mỗi tháng phải lớn hơn 0")
    for i, r in enumerate(rows, 1):
        P, n, pay, due, paid = r[3], r[4], r[5], r[6], r[8] or 0
        if any(r[j] in (None, "") for j in (0, 1, 7)):  # tên (r[2]) không bắt buộc để tính (L01)
            raise ValueError(f"Khoản {i}: thiếu loại, bên cho vay hoặc mục đích")
        for j, field in ((0, "loai"), (1, "ben_cho_vay"), (7, "muc_dich")):  # L18: chặn giá trị lạ
            if r[j] not in DM[field]:
                raise ValueError(f"Khoản {i}: {field} = {r[j]!r} ngoài danh mục")
        if r[9] not in (None, "") and r[9] not in DM["dang_tre_han"]:
            raise ValueError(f"Khoản {i}: dang_tre_han = {r[9]!r} ngoài danh mục")
        if kieu(r) is not None and kieu(r) not in DM["kieu_tra"]:  # D15
            raise ValueError(f"Khoản {i}: kieu_tra = {kieu(r)!r} ngoài danh mục")
        if not (due and due == int(due) and 1 <= due <= 31):
            raise ValueError(f"Khoản {i}: ngày đến hạn phải là số 1–31")
        if not (P and P > 0 and pay and pay > 0):
            raise ValueError(f"Khoản {i}: số tiền nhận và tiền mỗi kỳ phải lớn hơn 0")
        if not (n and n == int(n) and 1 <= n <= 120):
            raise ValueError(f"Khoản {i}: số kỳ phải là số nguyên 1–120")
        if n * pay < P and not goc_cuoi(kieu(r)):  # T11; gốc cuối kỳ thì gốc trả riêng (D15)
            raise ValueError(f"Khoản {i}: tổng phải trả {n * pay:,.0f} nhỏ hơn số tiền nhận {P:,.0f}")
        if not 0 <= paid <= n:
            raise ValueError(f"Khoản {i}: kỳ đã trả phải trong 0–{n}")


def validate_the(cards):
    """Chặn thẻ tín dụng nhập sai (D12, như T11). Thẻ: (ten, du_no, tien_lai, tra_moi_thang, ngay_den_han, dang_tre_han)."""
    for i, c in enumerate(cards, 1):
        B, L, P, due, late = c[1], c[2] or 0, c[3], c[4], c[5]
        if not (B and B > 0 and P and P > 0):
            raise ValueError(f"Thẻ {i}: dư nợ và tiền trả mỗi tháng phải lớn hơn 0")
        if not 0 <= L < B:
            raise ValueError(f"Thẻ {i}: tiền lãi sao kê phải từ 0 và nhỏ hơn dư nợ")
        if not (due and due == int(due) and 1 <= due <= 31):
            raise ValueError(f"Thẻ {i}: ngày đến hạn phải là số 1–31")
        if late not in (None, "") and late not in DM["dang_tre_han"]:
            raise ValueError(f"Thẻ {i}: dang_tre_han = {late!r} ngoài danh mục")


def the_chi_so(B, L, P):
    """Thẻ dư nợ B, lãi sao kê L, trả P/tháng → (lãi thật/năm, số tháng trả hết; inf nếu P ≤ L). D12."""
    i = L / B
    apr = (1 + i) ** 12 - 1
    if P <= L:
        return apr, math.inf
    # shortcut: coi lãi sao kê gần nhất là cố định; V2 mô phỏng dòng tiền thật
    n = B / P if L == 0 else -math.log(1 - L / P) / math.log1p(i)
    return apr, math.ceil(n - 1e-9)


def irr_apr(P, n, pay, kieu_tra=None):
    """Lãi suất thật/năm: giải r từ P = Σ pay/(1+r)^k (+ P/(1+r)^n nếu gốc cuối kỳ, D15) bằng chia đôi, APR = (1+r)^12 − 1."""
    goc = goc_cuoi(kieu_tra)
    if goc and pay <= 0:
        raise ValueError("Tiền lãi mỗi kỳ phải lớn hơn 0")
    if not goc and n * pay < P:
        raise ValueError("Tổng phải trả nhỏ hơn số tiền nhận (T11)")
    if not goc and n * pay == P:
        return 0.0
    lo, hi = 1e-12, max(10.0, 2 * pay / P)  # lãi tháng
    f = lambda r: sum(pay / (1 + r) ** k for k in range(1, n + 1)) + (P / (1 + r) ** n if goc else 0) - P
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (1 + lo) ** 12 - 1


def chi_phi_vay(P, n, pay, kieu_tra=None):
    return n * pay if goc_cuoi(kieu_tra) else n * pay - P


def nguong_nguoi_dung(user=None):
    """Ghép ngưỡng người dùng vào gợi ý và kiểm (D07, P12): ngưỡng khóa, khoảng, số nguyên, thứ tự Vàng < Cam < Đỏ."""
    t = dict(GOI_Y)
    for k, v in (user or {}).items():
        if k not in GOI_Y:
            raise ValueError(f"Ngưỡng lạ: {k}")
        if k in RULES["khoa"]:
            if v != GOI_Y[k]:
                raise ValueError(f"{k} là ngưỡng theo luật, không sửa được")
        elif not (isinstance(v, (int, float)) and RULES["khoang"][k][0] <= v <= RULES["khoang"][k][1]):
            raise ValueError(f"{k} = {v!r} ngoài khoảng {RULES['khoang'][k]}")
        elif k in RULES["so_nguyen"] and v != int(v):
            raise ValueError(f"{k} phải là số nguyên")
        t[k] = v
    for chain in RULES["thu_tu"]:
        if any(t[a] >= t[b] for a, b in zip(chain, chain[1:])):
            raise ValueError(f"Thứ tự ngưỡng phải tăng chặt: {chain}")
    return t


def _levels(t, income, payday, mine, aprs, the):
    """Mức từng quy tắc theo bộ ngưỡng t."""
    lv = lambda x, *pairs: next((m for th, m in pairs if x >= th), "Xanh")  # pairs từ nặng đến nhẹ
    M = sum(tien_ky_toi(r) for r in mine) + sum(c[3] for c, _, _ in the)
    dsr = M / income
    small = [r for r in mine if tien_ky_toi(r) < t["khoan_nho_tien_ky"]]
    many, big = len(small) >= t["khoan_nho_so_khoan"], sum(con_phai_tra(r) for r in small) >= income
    # shortcut: chu kỳ 30 ngày gần đúng (L06: lương ngày 1, hạn ngày 31 bị bỏ sót), sửa ở V1 khi có lịch trả
    near = lambda due: 1 <= (payday - due) % 30 <= t["don_han_so_ngay"]
    bunch = (sum(tien_ky_toi(r) for r in mine if near(r[6])) + sum(c[3] for c, _, _ in the if near(c[4]))) / income
    maxapr = max([a for _, a in aprs] + [a for _, a, _ in the], default=0)
    months = [n for _, _, n in the]
    nonT = [a for r, a in aprs if r[1] not in NHOM["tctd"]]
    rule = {
        "R01": lv(dsr, (t["dsr_do"], "Đỏ"), (t["dsr_cam"], "Cam"), (t["dsr_vang"], "Vàng")),
        "R02": "Cam" if small and many and big else "Vàng" if small and (many or big) else "Xanh",
        "R03": lv(maxapr, (t["apr_do"], "Đỏ"), (t["apr_cam"], "Cam"), (t["apr_vang"], "Vàng")),
        "R04": "Đỏ" if any(a >= t["apr_do_ngoai_tctd"] for a in nonT)
               else "Vàng" if any(a > t["apr_tran_dan_su"] for a in nonT) else "Xanh",
        "R05": lv(bunch, (t["don_han_cam"], "Cam"), (t["don_han_vang"], "Vàng")),
        "R07": "Đỏ" if any(r[7] in NHOM["vay_tra_no"] for r in mine) else "Xanh",
        "R08": "Đỏ" if any(x in NHOM["tre_han"] for x in [r[9] for r in mine] + [c[5] for c, _, _ in the]) else "Xanh",
        "R09": "Đỏ" if math.inf in months else "Vàng" if any(n > t["the_so_thang_vang"] for n in months) else "Xanh",
    }
    rule = {k: (v if ON[k] else "Tắt") for k, v in rule.items()}
    return rule, max(rule.values(), key=WORST.get), {"M": M, "dsr": dsr, "maxapr": maxapr, "bunch": bunch,
                                                    "so_khoan_nho": len(small),
                                                    "so_thang": max(months, default=0)}  # L25: ∞ nếu có thẻ không trả hết


def evaluate(income, payday, rows, nguong=None, cards=None):
    """Tính chỉ số + mức từng quy tắc cho một người, theo ngưỡng người dùng và theo ngưỡng gợi ý (D07).
    Không sửa `rows` (dùng được cho kiểm tra trước khi mua). Chỉ số M, dsr, maxapr, bunch theo ngưỡng người dùng."""
    t = nguong_nguoi_dung(nguong)
    validate(income, rows)
    validate_the(cards or [])
    mine = [r for r in rows if r[4] - r[8] > 0]  # khoản đang mở
    aprs = [(r, irr_apr(r[3], r[4], r[5], kieu(r))) for r in mine]
    the = [(c, *the_chi_so(c[1], c[2] or 0, c[3])) for c in cards or []]  # thẻ hợp lệ = đang mở (dư nợ > 0)
    rule, overall, m = _levels(t, income, payday, mine, aprs, the)
    rule_g, overall_g, _ = _levels(GOI_Y, income, payday, mine, aprs, the)
    return {"n_open": len(mine) + len(the), **m, "rules": rule, "overall": overall,
            "rules_goi_y": rule_g, "overall_goi_y": overall_g, "tu_dat": t != GOI_Y}


def thu_soc(income, payday, rows, muc_soc, nguong=None, cards=None, chi_thiet_yeu=None, tien_du_phong=None):
    """Thử sốc thu nhập (D16, SPEC công thức 9). Oracle mô phỏng từng tháng bằng vòng lặp thô,
    không dùng công thức đóng sau tháng H như engine → hai cách tính độc lập."""
    lo, hi = RULES["thu_soc"]["khoang"]
    if not (isinstance(muc_soc, (int, float)) and lo <= muc_soc <= hi):
        raise ValueError(f"Mức sốc phải trong khoảng {lo:.0%}–{hi:.0%}")
    if tien_du_phong is not None and tien_du_phong < 0:
        raise ValueError("Tiền dự phòng không được âm")
    if chi_thiet_yeu is not None and chi_thiet_yeu < 0:
        raise ValueError("Chi thiết yếu không được âm")
    nguong_nguoi_dung(nguong); validate(income, rows); validate_the(cards or [])
    ys = income * (1 - muc_soc)
    C, q = chi_thiet_yeu or 0, tien_du_phong or 0
    mine = [r for r in rows if r[4] - (r[8] or 0) > 0]
    the = [(c[3], the_chi_so(c[1], c[2] or 0, c[3])[1]) for c in cards or []]

    def tra(t):  # tiền phải trả tháng t
        s = 0
        for r in mine:
            con = r[4] - (r[8] or 0)
            if t <= con:
                s += r[5] + (r[3] if goc_cuoi(kieu(r)) and t == con else 0)
        return s + sum(p for p, n in the if t <= n)

    H = max([r[4] - (r[8] or 0) for r in mine] + [n for _, n in the if n != math.inf], default=0)
    n1 = tra(1)
    t = 0
    while True:
        t += 1
        if t > H and ys - C - tra(t) >= 0:
            thang = math.inf; break
        q += ys - C - tra(t)
        if q < -1e-6:
            thang = t - 1; break
        if t > 10 ** 6:
            raise RuntimeError("thu_soc không dừng")
    return {"thu_nhap_soc": ys, "du_thang_dau": ys - C - n1, "thang_tru_duoc": thang,
            "ket_qua": evaluate(ys, payday, rows, nguong, cards) if muc_soc < 1 else None}
