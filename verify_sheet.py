"""Đối chiếu tự động: công thức sheet (ews.xlsx, tính lại bằng LibreOffice) với oracle (oracle.py).
Nhóm ca: ca chuẩn T01–T12 (cases.py), ca biên L01–L03, toàn bộ người trong data.xlsx.
Chạy: python verify_sheet.py [ews.xlsx] [data.xlsx]   (cần LibreOffice; thoát mã 1 nếu có lệch)"""
import sys, os, glob, shutil, subprocess, tempfile
import openpyxl
from oracle import evaluate, RULE_CODES, RULES
from loi_nhan import loi_nhan
from cases import doi_chieu

sys.stdout.reconfigure(encoding="utf-8")
TPL = sys.argv[1] if len(sys.argv) > 1 else "ews.xlsx"
DATA = sys.argv[2] if len(sys.argv) > 2 else "data.xlsx"
SOFFICE = shutil.which("soffice") or r"C:\Program Files\LibreOffice\program\soffice.exe"
FIRST = 5
RULE_ROW = {"R01": 15, "R02": 16, "R03": 17, "R04": 18, "R05": 19, "R07": 21, "R08": 22, "R09": 23}
TOL = 1e-6
NG_ROW = {k: 7 + i for i, k in enumerate(RULES["nguong"])}  # cùng thứ tự với build.py

cases = doi_chieu(DATA)

tmp = tempfile.mkdtemp(prefix="ews_verify_")
os.makedirs(os.path.join(tmp, "calc"))
for i, (_, inc, pay, rows, _, ng, cards) in enumerate(cases):
    wb = openpyxl.load_workbook(TPL)
    wb["Hồ sơ"]["B4"] = inc; wb["Hồ sơ"]["B5"] = pay
    for key, v in (ng or {}).items():
        wb["Hồ sơ"][f"B{NG_ROW[key]}"] = v
    for j, r in enumerate(rows):
        for c, v in enumerate(r):
            wb["Khoản nợ"].cell(FIRST + j, 2 + c if c < 10 else 20, v)  # kieu_tra → cột T (D15)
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
