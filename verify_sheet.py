"""Đối chiếu tự động: công thức sheet (ews.xlsx, tính lại bằng LibreOffice) với oracle (oracle.py).
Nhóm ca: ca chuẩn T01–T12 (cases.py), ca biên L01–L03, toàn bộ người trong data.xlsx.
Chạy: python verify_sheet.py [ews.xlsx] [data.xlsx]   (cần LibreOffice; thoát mã 1 nếu có lệch)"""
import sys, os, glob, shutil, subprocess, tempfile
import openpyxl
from oracle import evaluate, normalize, RULE_CODES, RULES
from loi_nhan import loi_nhan
from cases import CASES, CARDS, INCOME, PAYDAY, row, card, S09_INCOME, S09_PAYDAY, S09_RAW

sys.stdout.reconfigure(encoding="utf-8")
TPL = sys.argv[1] if len(sys.argv) > 1 else "ews.xlsx"
DATA = sys.argv[2] if len(sys.argv) > 2 else "data.xlsx"
SOFFICE = shutil.which("soffice") or r"C:\Program Files\LibreOffice\program\soffice.exe"
FIRST = 5
RULE_ROW = {"R01": 15, "R02": 16, "R03": 17, "R04": 18, "R05": 19, "R07": 21, "R08": 22, "R09": 23}
TOL = 1e-6
NG_ROW = {k: 7 + i for i, k in enumerate(RULES["nguong"])}  # cùng thứ tự với build.py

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
wb = openpyxl.load_workbook(DATA, read_only=True)
items = list(wb["Khoản nợ"].iter_rows(values_only=True))[1:]
for p in list(wb["Hồ sơ"].iter_rows(values_only=True))[1:]:
    cases.append((p[0], p[2], p[3], [r[1:] for r in items if r[0] == p[0]], None, None, None))

tmp = tempfile.mkdtemp(prefix="ews_verify_")
os.makedirs(os.path.join(tmp, "calc"))
for i, (_, inc, pay, rows, _, ng, cards) in enumerate(cases):
    wb = openpyxl.load_workbook(TPL)
    wb["Hồ sơ"]["B4"] = inc; wb["Hồ sơ"]["B5"] = pay
    for key, v in (ng or {}).items():
        wb["Hồ sơ"][f"B{NG_ROW[key]}"] = v
    for j, r in enumerate(rows):
        for c, v in enumerate(r):
            wb["Khoản nợ"].cell(FIRST + j, 2 + c, v)
    for j, r in enumerate(cards or []):
        for c, v in enumerate(r):
            wb["Thẻ tín dụng"].cell(FIRST + j, 2 + c, v)
    wb.save(os.path.join(tmp, f"c{i:04d}.xlsx"))
subprocess.run([SOFFICE, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", os.path.join(tmp, "calc")]
               + sorted(glob.glob(os.path.join(tmp, "c*.xlsx"))), check=True, capture_output=True)

bad = 0
for i, (name, inc, pay, rows, want_overall, ng, cards) in enumerate(cases):
    w = openpyxl.load_workbook(os.path.join(tmp, "calc", f"c{i:04d}.xlsx"), data_only=True)["Cảnh báo"]
    got = {"overall": w["B3"].value, **{k: w[f"C{r}"].value for k, r in RULE_ROW.items()},
           "overall_goi_y": w["B4"].value, **{k + "_goi_y": w[f"D{r}"].value for k, r in RULE_ROW.items()},
           "tu_dat": bool(w["C4"].value), **{k + "_nhan": w[f"E{r}"].value or "" for k, r in RULE_ROW.items()},
           "n_open": w["B5"].value, "M": w["B6"].value, "dsr": w["B7"].value, "maxapr": w["B10"].value, "bunch": w["B12"].value}
    try:
        e = evaluate(inc, pay, rows, ng, cards)
        exp = {"overall": e["overall"], **e["rules"], **{k: e[k] for k in ("n_open", "M", "dsr", "maxapr", "bunch")},
               "overall_goi_y": e["overall_goi_y"], **{k + "_goi_y": v for k, v in e["rules_goi_y"].items()},
               "tu_dat": e["tu_dat"], **{k + "_nhan": v for k, v in loi_nhan(e).items() if k in RULE_ROW}}
    except ValueError:
        exp = {"overall": want_overall or "Kiểm tra lại dữ liệu"}
    diff = {k: (got[k], v) for k, v in exp.items()
            if not (isinstance(v, float) and isinstance(got[k], (int, float)) and abs(got[k] - v) <= TOL) and got[k] != v}
    if diff:
        bad += 1; print("LỆCH", name, diff)
print(f"\n{len(cases) - bad}/{len(cases)} ca khớp (sheet tính bằng LibreOffice vs oracle)")
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(1 if bad else 0)
