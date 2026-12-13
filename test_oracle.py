"""Bộ kiểm thử chuẩn T01–T12 + ca biên cho oracle (SPEC.md, mục Tiêu chí nghiệm thu).
Chạy: python test_oracle.py   (hoặc: pytest test_oracle.py)"""
from cases import CASES, CARDS, INCOME, PAYDAY, T10_NEW, BIEN, GOC_CUOI, row, card
from oracle import thu_soc
from oracle import evaluate, irr_apr, chi_phi_vay, validate, the_chi_so


def ev(case, income=INCOME):
    return evaluate(income, PAYDAY, CASES[case])


def raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def near(x, y, tol=0.001):  # 0,1 điểm %
    return abs(x - y) <= tol


# ---------- 12 ca chuẩn ----------
def test_T01_dsr_vang():
    r = ev("T01")
    assert r["M"] == 5e6 and near(r["dsr"], 1 / 3)
    assert r["rules"]["R01"] == "Vàng" and r["overall"] == "Vàng"


def test_T02_dsr_do():
    r = ev("T02")
    assert r["M"] == 8e6 and near(r["dsr"], 8 / 15)
    assert r["rules"]["R01"] == "Đỏ" and r["overall"] == "Đỏ"


def test_T03_apr_do_va_chi_phi():
    assert near(irr_apr(1.2e6, 6, 230000), 0.628)
    assert chi_phi_vay(1.2e6, 6, 230000) == 180000
    assert ev("T03")["rules"]["R03"] == "Đỏ"


def test_T04_apr_cam():  # 2.x: Vàng → 3.0.0: Cam (D08, 35% ≤ 39,2% < 50%)
    assert near(irr_apr(3e6, 6, 550000), 0.392)
    assert ev("T04")["rules"]["R03"] == "Cam" and ev("T04")["overall"] == "Cam"


def test_T05_ca_nhan_r03_r04_vang():
    assert near(irr_apr(2e6, 3, 700000), 0.342)
    r = ev("T05")["rules"]
    assert r["R03"] == "Vàng" and r["R04"] == "Vàng"


def test_T13_phi_mot_lan():  # D10: phí 5% trừ vào số tiền nhận → APR > 0
    assert irr_apr(1.8e6, 6, 300000) == 0
    assert near(irr_apr(1.8e6 * 0.95, 6, 300000), 0.194)
    assert chi_phi_vay(1.71e6, 6, 300000) == 90000


def test_T06_bnpl_lai_0():
    assert irr_apr(1.2e6, 6, 200000) == 0
    assert ev("T06")["rules"]["R03"] == "Xanh"


def test_T07_nhieu_khoan_nho():
    r = ev("T07")
    assert r["rules"]["R02"] == "Vàng" and r["rules"]["R01"] == "Xanh"
    assert near(r["dsr"], 2 / 15)


def test_T08_don_han():
    r = ev("T08")
    assert near(r["bunch"], 0.16) and r["rules"]["R05"] == "Vàng"


def test_T09_vay_tra_no():
    r = ev("T09")
    assert r["rules"]["R07"] == "Đỏ" and r["overall"] == "Đỏ"


def test_T10_kiem_tra_truoc_khi_mua_khong_luu():
    rows = CASES["T01"]
    snapshot = list(rows)
    before = evaluate(INCOME, PAYDAY, rows)
    after = evaluate(INCOME, PAYDAY, rows + [T10_NEW])
    assert near(before["dsr"], 5 / 15) and near(after["dsr"], 7 / 15)
    assert rows == snapshot and len(rows) == 3  # không lưu khoản dự định


def test_T11_chan_du_lieu_sai():
    assert raises(ev, "T11")                      # tổng phải trả < số tiền nhận
    assert raises(irr_apr, 3e6, 6, 400000)
    assert raises(ev, "T01", 0)                   # thu nhập = 0
    assert raises(ev, "T01", None)                # thu nhập để trống
    assert not raises(validate, INCOME, CASES["T06"])  # bằng nhau là hợp lệ (APR 0)


def test_T12_mot_ky():
    assert near(irr_apr(1e6, 1, 1.1e6), 1.1 ** 12 - 1)
    ev("T12")  # không lỗi chia cho 0


# ---------- ca biên ----------
def test_khoan_da_tra_xong_khong_tinh():
    rows = [row("App vay", 3e6, 3, 1e6, muc="Trả khoản khác", paid=3, late="Có")]
    r = evaluate(INCOME, PAYDAY, rows)
    assert r["n_open"] == 0 and r["M"] == 0
    assert r["rules"]["R07"] == "Xanh" and r["rules"]["R08"] == "Xanh"


def test_nguong_dsr_bang_dung_30_la_vang():
    r = evaluate(INCOME, PAYDAY, [row("Trả góp", 27e6, 6, 4.5e6)])
    assert r["rules"]["R01"] == "Vàng"


def test_khong_ro_nguon_lai_cao_r04_do():
    r = evaluate(INCOME, PAYDAY, [row("App vay", 2e6, 2, 1.5e6, ben="Không rõ")])
    assert r["rules"]["R04"] == "Đỏ"


def test_tctd_lai_cao_khong_bat_r04():
    r = evaluate(INCOME, PAYDAY, [row("App vay", 2e6, 2, 1.5e6)])
    assert r["rules"]["R04"] == "Xanh" and r["rules"]["R03"] == "Đỏ"


def test_ky_da_tra_vuot_so_ky_bi_chan():
    assert raises(validate, INCOME, [row("Trả góp", 3e6, 6, 550000, paid=7)])


def test_thieu_truong_bat_buoc_bi_chan_thieu_ten_van_tinh():
    r = CASES["T04"][0]
    assert raises(validate, INCOME, [r[:6] + (None,) + r[7:]])   # thiếu ngày đến hạn
    assert raises(validate, INCOME, [(None,) + r[1:]])           # thiếu loại
    no_name = [x[:2] + (None,) + x[3:] for x in CASES["T01"]]
    assert evaluate(INCOME, PAYDAY, no_name)["overall"] == "Vàng"  # L01: thiếu tên vẫn tính như T01


def test_khong_co_no_la_xanh():
    assert evaluate(INCOME, PAYDAY, [])["overall"] == "Xanh"


# ---------- L18 / D06: danh mục, nhóm, đồng nghĩa ----------
def test_L18_gia_tri_ngoai_danh_muc_bi_chan():
    assert raises(validate, INCOME, [row("Trả góp", 3e6, 6, 550000, ben="Ngân hàng X")])
    assert raises(validate, INCOME, [row("Vay gì đó", 3e6, 6, 550000)])
    assert raises(validate, INCOME, [row("Trả góp", 3e6, 6, 550000, muc="Trả nợ khoản khác")])
    assert raises(validate, INCOME, [row("Trả góp", 3e6, 6, 550000, late="có")])


def test_D06_ngan_hang_thuoc_nhom_tctd_khong_r04():
    r = evaluate(INCOME, PAYDAY, [row("Vay ngân hàng", 1.2e6, 6, 230000, ben="Ngân hàng")])
    assert r["rules"]["R03"] == "Đỏ" and r["rules"]["R04"] == "Xanh"


def test_D06_vi_dien_tu_bnpl_van_xet_r04():
    r = evaluate(INCOME, PAYDAY, [row("Mua trước trả sau", 3e6, 6, 550000, ben="Ví điện tử / BNPL")])
    assert r["rules"]["R04"] == "Vàng"


def test_D06_muc_dich_moi_hop_le():
    for m in ("Học tập / Công việc", "Kinh doanh nhỏ"):
        assert evaluate(INCOME, PAYDAY, [row("Vay tiêu dùng", 3e6, 6, 550000, muc=m)])["rules"]["R07"] == "Xanh"


def test_D06_normalize_dong_nghia_va_giu_gia_tri_la():
    from oracle import normalize
    r = normalize([row("Vay cá nhân / người quen", 6e6, 4, 1.65e6, ben="Cá nhân / Người quen", muc="Trả nợ khoản khác")])[0]
    assert (r[0], r[1], r[7]) == ("Vay người quen", "Cá nhân", "Trả khoản khác")
    assert normalize([row("Trả góp", 3e6, 6, 550000, ben="Ngân hàng X")])[0][1] == "Ngân hàng X"  # không đoán


def test_S09_khao_sat_hoi_quy_r07():
    """Khảo sát V0, S09 (ẩn danh, chỉ giữ số): trước D06 mất R07 do L18."""
    from oracle import normalize
    from cases import S09_RAW as rows
    assert raises(evaluate, 11.5e6, 5, rows)  # thô: bị chặn, không đi qua im lặng
    r = evaluate(11.5e6, 5, normalize(rows))
    assert r["rules"]["R07"] == "Đỏ" and r["rules"]["R04"] == "Vàng" and r["overall"] == "Đỏ"
    assert near(r["dsr"], 4.06e6 / 11.5e6)


# ---------- D08: mức Cam ----------
def test_D08_dsr_cam_bien_40():
    assert evaluate(INCOME, PAYDAY, [row("Trả góp", 36e6, 6, 6e6)])["rules"]["R01"] == "Cam"      # đúng 40%
    assert evaluate(INCOME, PAYDAY, [row("Trả góp", 35.4e6, 6, 5.9e6)])["rules"]["R01"] == "Vàng"  # 39,3%


def test_D08_apr_cam_va_vang():
    assert ev("T05")["rules"]["R03"] == "Vàng"   # 34,2% < 35%
    assert ev("T03")["rules"]["R03"] == "Đỏ"     # 62,8% ≥ 50%


def test_D08_don_han_cam_25():
    rows = [row("Trả góp", 7.5e6, 6, 1.25e6, due=d) for d in (3, 4, 5)]  # 3,75 tr / 15 tr = 25%
    r = evaluate(INCOME, PAYDAY, rows)
    assert near(r["bunch"], 0.25) and r["rules"]["R05"] == "Cam"
    assert ev("T08")["rules"]["R05"] == "Vàng"   # 16%


def test_D08_r02_cam_khi_du_hai_dieu_kien():
    rows = [row("Mua trước trả sau", 3.6e6, 4, 900000) for _ in range(5)]  # 5 khoản nhỏ, còn 18 tr ≥ 15 tr
    assert evaluate(INCOME, PAYDAY, rows)["rules"]["R02"] == "Cam"
    assert ev("T07")["rules"]["R02"] == "Vàng"   # chỉ đủ điều kiện số khoản


def test_D08_muc_tong_do_hon_cam_hon_vang():
    assert evaluate(INCOME, PAYDAY, CASES["T04"] + CASES["T01"])["overall"] == "Cam"
    assert evaluate(INCOME, PAYDAY, CASES["T04"] + CASES["T09"])["overall"] == "Đỏ"


def test_D08_r04_khong_co_cam():
    r = evaluate(INCOME, PAYDAY, [row("Vay người quen", 3e6, 6, 550000, ben="Cá nhân")])  # 39,2%
    assert r["rules"]["R04"] == "Vàng" and r["rules"]["R03"] == "Cam"


# ---------- D07: ngưỡng người dùng ----------
def test_D07_mac_dinh_hai_bo_muc_trung_nhau():
    r = ev("T01")
    assert not r["tu_dat"] and r["overall_goi_y"] == r["overall"] and r["rules_goi_y"] == r["rules"]


def test_D07_nguong_tu_dat_va_muc_theo_goi_y():
    r = evaluate(INCOME, PAYDAY, CASES["T01"], {"dsr_vang": 0.35})   # DSR 33,3%
    assert r["tu_dat"] and r["rules"]["R01"] == "Xanh" and r["overall"] == "Xanh"
    assert r["rules_goi_y"]["R01"] == "Vàng" and r["overall_goi_y"] == "Vàng"


def test_D07_nguong_khoa_bi_chan():
    assert raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"apr_tran_dan_su": 0.3})
    assert raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"apr_do_ngoai_tctd": 2.0})
    assert not raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"apr_tran_dan_su": 0.2})  # bằng giá trị khóa: hợp lệ


def test_D07_ngoai_khoang_sai_thu_tu_sai_ten_bi_chan():
    assert raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"dsr_vang": 0.05})          # < 10%
    assert raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"dsr_do": 0.70})            # > 60%
    assert raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"dsr_vang": 0.40})          # = Cam 40%: phải nhỏ hơn chặt
    assert raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"don_han_so_ngay": 5.5})    # phải số nguyên
    assert raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"dsr_xanh": 0.2})           # tên lạ
    assert not raises(evaluate, INCOME, PAYDAY, CASES["T01"], {"dsr_vang": 0.10, "dsr_do": 0.60})  # biên khoảng


def test_D07_r03_chinh_duoc_r04_khoa():
    apr = irr_apr(2e6, 3, 693000)
    assert 0.20 < apr < 0.30
    rows = [row("Vay người quen", 2e6, 3, 693000, ben="Cá nhân")]
    r = evaluate(INCOME, PAYDAY, rows, {"apr_vang": 0.30})
    assert r["rules"]["R03"] == "Xanh" and r["rules"]["R04"] == "Vàng"   # R04 theo trần luật, không theo apr_vang


def test_D07_nguong_khoan_nho_va_so_ngay():
    r = evaluate(INCOME, PAYDAY, CASES["T07"], {"khoan_nho_so_khoan": 6})
    assert r["rules"]["R02"] == "Xanh" and r["rules_goi_y"]["R02"] == "Vàng"
    r = evaluate(INCOME, PAYDAY, CASES["T08"], {"don_han_so_ngay": 3})   # hạn ngày 3–5, lương 10 → cách 5–7 ngày
    assert r["rules"]["R05"] == "Xanh" and r["rules_goi_y"]["R05"] == "Vàng"



# ---------- D12: thẻ tín dụng dư nợ + R09 (4.0.0) ----------
def evc(case, nguong=None, rows=()):
    return evaluate(INCOME, PAYDAY, list(rows), nguong, CARDS[case])


def test_T14_the_tra_29_thang_vang():
    apr, n = the_chi_so(20e6, 500000, 1e6)
    assert near(apr, 1.025 ** 12 - 1) and near(apr, 0.3449) and n == 29
    r = evc("T14")
    assert r["rules"]["R09"] == "Vàng" and r["rules"]["R03"] == "Vàng" and r["rules"]["R01"] == "Xanh"
    assert r["M"] == 1e6 and near(r["dsr"], 1 / 15) and r["n_open"] == 1 and r["so_thang"] == 29
    assert r["rules"]["R02"] == "Xanh" and r["rules"]["R04"] == "Xanh"   # thẻ không vào R02, R04
    r = evc("T14", {"the_so_thang_vang": 36})
    assert r["rules"]["R09"] == "Xanh" and r["rules_goi_y"]["R09"] == "Vàng"


def test_T15_the_khong_bao_gio_het_do():
    assert the_chi_so(20e6, 500000, 500000)[1] == float("inf")
    r = evc("T15")
    assert r["rules"]["R09"] == "Đỏ" and r["overall"] == "Đỏ" and r["so_thang"] == float("inf")   # L25: ∞, không phải 0


def test_T16_the_khong_lai():
    assert the_chi_so(20e6, 0, 5e6) == (0.0, 4)
    r = evc("T16")
    assert r["rules"]["R09"] == "Xanh" and r["maxapr"] == 0 and r["rules"]["R03"] == "Xanh"
    assert r["rules"]["R01"] == "Vàng"   # trả 5tr / 15tr = 33% (lỗi test lần đầu: quên R01, ghi JOURNAL)


def test_T17_the_sai_bi_chan():
    for c in (card(20e6, 20e6, 1e6), card(20e6, 500000, 0), card(0, 0, 1e6), card(20e6, -1, 1e6),
              card(20e6, 500000, 1e6, due=0), card(20e6, 500000, 1e6, late="có"), card(None, 0, 1e6)):
        assert raises(evaluate, INCOME, PAYDAY, [], None, [c]), c


def test_D12_the_cong_vao_dsr_don_han_tre_han():
    r = evaluate(INCOME, PAYDAY, CASES["T01"], None, [card(20e6, 500000, 2e6, due=5, late="Có")])
    assert r["M"] == 7e6 and r["rules"]["R01"] == "Cam"          # 46,7%
    assert near(r["bunch"], 2 / 15) and r["rules"]["R08"] == "Đỏ"
    assert r["n_open"] == 4


def test_D12_khong_the_khong_doi_ket_qua_cu():
    for k in ("T01", "T02", "T03", "T09"):
        assert evaluate(INCOME, PAYDAY, CASES[k]) == evaluate(INCOME, PAYDAY, CASES[k], None, [])
        assert evaluate(INCOME, PAYDAY, CASES[k])["rules"]["R09"] == "Xanh"


# ---------- L25–L27: ca biên engine V1 tìm ra (13/12/2026) ----------
# ---------- D15 (5.0.0): trả lãi, gốc cuối kỳ ----------
def test_T18_goc_cuoi_ky_apr_that():
    assert near(irr_apr(5e6, 12, 800000, GOC_CUOI), 1.16 ** 12 - 1) and near(irr_apr(5e6, 12, 800000, GOC_CUOI), 4.936)
    assert near(irr_apr(5e6, 12, 800000), 2.816)                     # cùng số liệu nhập Trả đều: báo thấp (L34)
    assert chi_phi_vay(5e6, 12, 800000, GOC_CUOI) == 9.6e6
    r = ev("T18")
    assert r["rules"]["R03"] == "Đỏ" and r["rules"]["R04"] == "Đỏ" and r["overall"] == "Đỏ"
    assert r["M"] == 800000 and near(r["dsr"], 0.8 / 15) and r["rules"]["R01"] == "Xanh"


def test_T19_ky_cuoi_tinh_ca_goc():
    r = ev("T19")
    assert r["M"] == 5.8e6 and near(r["dsr"], 5.8 / 15) and r["rules"]["R01"] == "Vàng"


def test_T20_goc_cuoi_khong_chan_T11():
    assert not raises(validate, INCOME, CASES["T20"])
    assert near(irr_apr(5e6, 2, 100000, GOC_CUOI), 1.02 ** 12 - 1)
    r = ev("T20")
    assert r["rules"]["R03"] == "Vàng" and r["rules"]["R04"] == "Xanh"


def test_T21_kieu_tra_la_bi_chan():
    assert raises(ev, "T21")
    assert raises(irr_apr, 5e6, 12, 0, GOC_CUOI) or raises(validate, INCOME, [row("Vay người quen", 5e6, 12, 0, kieu=GOC_CUOI)])


def test_D15_R05_R02_dung_tien_ky_toi():
    r = evb("D15 kỳ cuối sát lương (R05 tính cả gốc)")
    assert near(r["bunch"], 5.8 / 15) and r["rules"]["R05"] == "Cam"
    r = evb("D15 khoản nhỏ gốc cuối (R02 còn trả gồm gốc)")
    assert r["so_khoan_nho"] == 1 and r["rules"]["R02"] == "Vàng"     # 12×300k + 20tr gốc ≥ 15tr thu nhập
    assert evb("D15 Trả đều ghi rõ = bỏ trống") == ev("T04")          # hồi quy: Trả đều không đổi kết quả


def evb(k):
    inc, rows, cards, ng = BIEN[k]
    return evaluate(inc, PAYDAY, rows, ng, cards)


def test_L26_bien_R02_R09():
    assert evb("L26 R02 tổng còn trả đúng 1 tháng thu nhập")["rules"]["R02"] == "Vàng"   # ≥ thu nhập
    r = evb("L26 R09 thẻ đúng 24 tháng")
    assert r["so_thang"] == 24 and r["rules"]["R09"] == "Xanh"                          # > 24 mới Vàng
    assert evb("L26 R09 thẻ 24 tháng, ngưỡng 23")["rules"]["R09"] == "Vàng"
    r = evb("L26 làm tròn DSR 37,5%")
    assert r["dsr"] == 0.375 and r["rules"]["R01"] == "Vàng"


def test_L26_ke_bien_R04():
    r = evb("L26 R04 kề dưới 20% (6×175.710)")
    assert 0.1999 < r["maxapr"] < 0.2 and r["rules"]["R04"] == "Xanh" and r["rules"]["R03"] == "Xanh" and r["overall"] == "Xanh"
    r = evb("L26 R04 kề trên 20% (6×175.711)")
    assert 0.2 < r["maxapr"] < 0.2001 and r["rules"]["R04"] == "Vàng" and r["rules"]["R03"] == "Vàng" and r["overall"] == "Vàng"


def test_L25_hai_the_so_thang_vo_cuc():
    r = evb("L25 2 thẻ: 1 không trả hết + 1 trả 30 tháng")
    assert r["so_thang"] == float("inf") and r["rules"]["R09"] == "Đỏ"


def test_L27_the_khong_vao_R02():
    r = evb("L27 4 khoản nhỏ + thẻ trả 500k")
    assert r["rules"]["R02"] == "Xanh" and r["so_khoan_nho"] == 4 and r["n_open"] == 5


# ---------- D16: thử sốc thu nhập (công thức 9) ----------
INF = float("inf")


def test_T22_soc_20_cam_va_khong_doi_muc_chung():
    s = thu_soc(INCOME, PAYDAY, CASES["T01"], 0.2)
    assert s["thu_nhap_soc"] == 12e6 and near(s["ket_qua"]["dsr"], 5 / 12)
    assert s["ket_qua"]["rules"]["R01"] == "Cam" and s["ket_qua"]["overall"] == "Cam"
    assert s["thang_tru_duoc"] == INF and s["du_thang_dau"] == 7e6
    assert ev("T01")["overall"] == "Vàng"


def test_T23_soc_40_do():
    s = thu_soc(INCOME, PAYDAY, CASES["T01"], 0.4)
    assert near(s["ket_qua"]["dsr"], 5 / 9) and s["ket_qua"]["rules"]["R01"] == "Đỏ"


def test_T24_soc_100_tru_2_thang():
    s = thu_soc(INCOME, PAYDAY, CASES["T01"], 1, chi_thiet_yeu=4e6, tien_du_phong=20e6)
    assert s["ket_qua"] is None and s["du_thang_dau"] == -9e6 and s["thang_tru_duoc"] == 2


def test_T25_het_no_thi_du_tru_mai():
    s = thu_soc(INCOME, PAYDAY, CASES["T01"], 0.4, chi_thiet_yeu=6e6, tien_du_phong=15e6)
    assert s["thang_tru_duoc"] == INF and s["ket_qua"]["overall"] == "Đỏ"


def test_T26_sau_thang_H_van_am():
    s = thu_soc(INCOME, PAYDAY, CASES["T01"], 1, chi_thiet_yeu=4e6, tien_du_phong=60e6)
    assert s["thang_tru_duoc"] == 7


def test_T27_goc_cuoi_ky_cuoi():
    s = thu_soc(INCOME, PAYDAY, CASES["T19"], 0.7)
    assert near(s["thu_nhap_soc"], 4.5e6, 1) and near(s["du_thang_dau"], -1.3e6, 1)
    assert s["thang_tru_duoc"] == 0 and near(s["ket_qua"]["dsr"], 5.8 / 4.5) and s["ket_qua"]["rules"]["R01"] == "Đỏ"


def test_T28_the_khong_tra_het_quy_ve_0_van_tinh():
    s = thu_soc(INCOME, PAYDAY, [], 1, tien_du_phong=2e6, cards=CARDS["T15"])
    assert s["thang_tru_duoc"] == 4 and s["ket_qua"] is None


def test_T28b_the_huu_han_T14():  # 29 tháng × 1tr, thu nhập sau sốc 0, dự phòng 30tr → 29 tháng rồi hết nợ, d = 0 → ∞
    s = thu_soc(INCOME, PAYDAY, [], 1, tien_du_phong=30e6, cards=CARDS["T14"])
    assert s["thang_tru_duoc"] == INF
    s = thu_soc(INCOME, PAYDAY, [], 1, tien_du_phong=28.5e6, cards=CARDS["T14"])
    assert s["thang_tru_duoc"] == 28


def test_T28c_quy_ve_0_truoc_thang_H():  # quỹ 18 → 9 → 0: tháng 2 vẫn tính là trụ được
    s = thu_soc(INCOME, PAYDAY, CASES["T01"], 1, chi_thiet_yeu=4e6, tien_du_phong=18e6)
    assert s["thang_tru_duoc"] == 2


def test_L35_sai_so_va_the_huu_han():
    assert thu_soc(INCOME, PAYDAY, CASES["T01"], 0.54, chi_thiet_yeu=2e6, tien_du_phong=3e5)["thang_tru_duoc"] == 3
    assert thu_soc(INCOME, PAYDAY, [], 0.9, chi_thiet_yeu=1.6e6, tien_du_phong=3e5)["thang_tru_duoc"] == 3
    assert thu_soc(INCOME, PAYDAY, [], 1, tien_du_phong=20e6, cards=CARDS["T16"])["thang_tru_duoc"] == INF


def test_T29_chan():
    for m in (0, 1.2, 0.04):
        assert raises(thu_soc, INCOME, PAYDAY, CASES["T01"], m), m
    assert raises(lambda: thu_soc(INCOME, PAYDAY, CASES["T01"], 0.2, tien_du_phong=-1))
    assert raises(lambda: thu_soc(INCOME, PAYDAY, CASES["T11"], 0.2))


if __name__ == "__main__":
    import sys
    tests = [(k, v) for k, v in dict(globals()).items() if k.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn(); print("ĐẠT ", name)
        except AssertionError as e:
            failed += 1; print("TRƯỢT", name, e)
    print(f"\n{len(tests) - failed}/{len(tests)} đạt")
    sys.exit(1 if failed else 0)
