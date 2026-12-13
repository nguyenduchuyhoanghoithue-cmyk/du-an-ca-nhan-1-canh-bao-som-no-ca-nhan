"""Sinh bộ dữ liệu giả lập (synthetic) cho hệ thống cảnh báo sớm nợ cá nhân V0.
Cột khoản nợ khớp đúng cột B–K của sheet 'Khoản nợ' để copy-paste.
Kèm 'đáp án' mức cảnh báo tính bằng Python độc lập với sheet (oracle) để đối chiếu.
Usage: python3 gen.py out.xlsx [n_people] [seed]"""
import sys, random, math
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from oracle import RULES, TCTD, RULE_CODES, evaluate, irr_apr  # oracle độc lập với sheet (D04)

OUT = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 200
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
rnd = random.Random(SEED)
rnd_kieu = random.Random(SEED + 1)  # D15: nguồn ngẫu nhiên riêng để các khoản cũ giữ nguyên giá trị
GOC_CUOI = "Trả lãi, gốc cuối kỳ"

GROUPS = [  # (nhóm, tỷ trọng, median thu nhập triệu, sigma)
    ("Sinh viên làm thêm", 0.35, 4.5, 0.30),
    ("Mới đi làm (≤2 năm)", 0.40, 9.0, 0.30),
    ("Lao động phổ thông/dịch vụ", 0.25, 8.0, 0.25),
]
PAYDAYS = [1, 5, 10, 10, 10, 15, 20, 25, 25, 30]
N_ITEMS = [(1, .40), (2, .30), (3, .15), (4, .07), (5, .05), (6, .03)]
TYPES = [("Mua trước trả sau", .35), ("Trả góp", .25), ("App vay", .15),
         ("Vay người quen", .15), ("Thẻ tín dụng", .10)]


def pick(pairs):
    x, acc = rnd.random(), 0
    for v, p in pairs:
        acc += p
        if x < acc: return v
    return pairs[-1][0]


def r1000(x): return int(round(x / 1000.0)) * 1000


def pmt_from_apr(P, n, apr):
    if apr <= 0: return P / n
    r = (1 + apr) ** (1 / 12) - 1
    return P * r / (1 - (1 + r) ** -n)


def make_item(typ, income):
    """Trả về (bên cho vay, tên, số tiền nhận, số kỳ, APR danh nghĩa, mục đích)."""
    if typ == "Mua trước trả sau":
        P = rnd.uniform(0.3, 3.0) * 1e6; n = rnd.choice([3, 4, 6])
        apr = 0 if rnd.random() < .7 else rnd.uniform(.15, .40)
        return TCTD, rnd.choice(["Quần áo", "Mỹ phẩm", "Tai nghe", "Giày", "Đồ gia dụng"]), P, n, apr, "Mua sắm"
    if typ == "Trả góp":
        P = income * rnd.uniform(0.5, 2.5); n = rnd.choice([6, 9, 12])
        apr = 0 if rnd.random() < .4 else rnd.uniform(.15, .45)
        return TCTD, rnd.choice(["Điện thoại", "Laptop", "Xe máy", "Máy tính bảng"]), P, n, apr, "Mua sắm"
    if typ == "Thẻ tín dụng":
        P = income * rnd.uniform(0.5, 2.0); n = rnd.choice([6, 12])
        return TCTD, "Dư nợ thẻ chuyển trả góp", P, n, rnd.uniform(.25, .35), rnd.choice(["Mua sắm", "Sinh hoạt"])
    if typ == "App vay":
        P = rnd.uniform(1, 8) * 1e6
        purpose = pick([("Sinh hoạt", .45), ("Khẩn cấp", .30), ("Trả khoản khác", .15), ("Mua sắm", .10)])
        if rnd.random() < .7:   # công ty tài chính được cấp phép
            return TCTD, "Vay tiêu dùng qua app", P, rnd.choice([6, 9, 12]), rnd.uniform(.30, .60), purpose
        return "Không rõ", "App vay nhanh", P, rnd.choice([1, 2, 3]), rnd.uniform(1.0, 7.0), purpose
    # Vay người quen
    P = rnd.uniform(1, 20) * 1e6
    apr = 0 if rnd.random() < .7 else rnd.uniform(.20, 1.20)
    purpose = pick([("Khẩn cấp", .40), ("Sinh hoạt", .30), ("Trả khoản khác", .15), ("Mua sắm", .15)])
    return "Cá nhân", "Vay người quen", P, rnd.choice([2, 3, 6, 10, 12]), apr, purpose


people, items = [], []
for i in range(1, N + 1):
    pid = f"P{i:03d}"
    grp, _, med, sg = pick([(g, g[1]) for g in GROUPS])
    income = r1000(med * 1e6 * math.exp(rnd.gauss(0, sg)))
    payday = rnd.choice(PAYDAYS)
    ess = r1000(income * rnd.uniform(.55, .80))
    people.append([pid, grp, income, payday, ess])
    if rnd.random() >= .60:  # ~60% người trẻ có ≥1 khoản nợ tiêu dùng (VNPAY 2025)
        continue
    rows = []
    for _ in range(pick(N_ITEMS)):
        typ = pick(TYPES)
        lender, name, P, n, apr, purpose = make_item(typ, income)
        P = r1000(P)
        pay = r1000(pmt_from_apr(P, n, apr))
        kieu = None
        if lender == "Cá nhân" and apr > 0 and rnd_kieu.random() < .5:  # D15: vay người quen hay trả lãi hằng tháng, gốc cuối kỳ
            kieu, pay = GOC_CUOI, r1000(P * ((1 + apr) ** (1 / 12) - 1))
        if apr == 0: P = n * pay  # L04: làm tròn tiền mỗi kỳ có thể làm n×pay < P (vi phạm T11); lãi 0% thì giá = tổng trả
        paid = rnd.randint(0, n - 1)
        rows.append([pid, typ, lender, name, P, n, pay, rnd.randint(1, 28), purpose, paid, "Không", kieu])
    if rnd.random() < .25:  # ~25% thường quên/chậm thanh toán (VNPAY 2025)
        rnd.choice(rows)[10] = "Có"
    items += rows


# ---------- Đáp án: oracle (oracle.py) tính lại theo đặc tả, độc lập với công thức sheet ----------
labels = []
for pid, grp, inc, payday, ess in people:
    e = evaluate(inc, payday, [r[1:] for r in items if r[0] == pid])  # ValueError nếu dữ liệu sinh ra vi phạm T11
    labels.append([pid, e["n_open"], e["M"], e["dsr"], e["maxapr"], e["bunch"]]
                  + [e["rules"][c] for c in RULE_CODES] + [e["overall"]])

# self-check: oracle khớp ca T03 trong đặc tả (1,2tr, 6×230k → ~62,8%)
assert abs(irr_apr(1.2e6, 6, 230000) - 0.628) < 0.002

# ---------- Ghi file ----------
wb = Workbook()
B = Font(bold=True); H = PatternFill("solid", fgColor="DDE4EE")
def sheet(ws, header, rows, fmts=None):
    ws.append(header)
    for c in ws[1]: c.font = B; c.fill = H
    for r in rows: ws.append(r)
    for col, f in (fmts or {}).items():
        for c in ws[col][1:]: c.number_format = f
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = max(10, min(32, max(len(str(c.value or "")) for c in col) + 2))
    ws.freeze_panes = "B2"

ws = wb.active; ws.title = "Đọc trước"
for line in [
    "BỘ DỮ LIỆU GIẢ LẬP — KHÔNG PHẢI DỮ LIỆU NGƯỜI THẬT",
    f"{N} hồ sơ người 18–30 tuổi, sinh bằng Python (seed cố định, tái lập được). Tên người không có, chỉ có mã P001…",
    "",
    "Cách dùng với sheet V0:",
    "1. Chọn 1 mã người ở sheet 'Hồ sơ' → nhập thu nhập, ngày lương, chi thiết yếu vào sheet 'Hồ sơ' của V0.",
    "2. Lọc sheet 'Khoản nợ' theo mã đó → copy cột Loại … Đang trễ hạn? → dán vào cột B–K của V0; cột Kiểu trả → cột T.",
    "3. So mức tổng của V0 với cột 'Mức tổng' ở sheet 'Đáp án'. Khác nhau = có lỗi ở sheet hoặc ở đáp án → ghi vào nhật ký lỗi.",
    "",
    "Giả định hiệu chỉnh (nguồn công khai):",
    "- ~60% có ≥1 khoản nợ tiêu dùng; ~25% người có nợ từng trễ/quên trả — Báo cáo Tài chính Tiêu dùng 2025 của VNPAY (qua 24hmoney).",
    "- Thu nhập: sinh viên ~4,5tr; mới đi làm ~9tr; lao động phổ thông ~8tr (phân phối log-normal) — mốc: thu nhập BQ lao động Q3/2026 = 9,2tr (Cục Thống kê).",
    "- Mua trước trả sau phổ biến nhất trong các loại (TGM Research 2025: gần nửa người mua online dùng BNPL).",
    "- Vay người thân/bạn bè khá phổ biến (~30% trong Global Findex VN) → 15% số khoản.",
    "- App vay: 70% công ty tài chính được cấp phép (lãi 30–60%/năm), 30% không rõ nguồn (lãi 100–700%/năm, kỳ ngắn).",
    "- Các tỷ lệ còn lại (số khoản/người, kỳ hạn, mục đích) là giả định của người lập — cần thay bằng số liệu khảo sát thật.",
    "",
    "Sheet 'Đáp án' tính bằng Python độc lập theo đặc tả (R01–R05, R07, R08; R06 chưa áp dụng).",
    f"Bộ quy tắc phiên bản {RULES['phien_ban']} (rules.json, hiệu lực {RULES['ngay_hieu_luc']}).",
]:
    ws.append([line])
ws["A1"].font = Font(bold=True, size=13, color="C00000")
ws.column_dimensions["A"].width = 130

sheet(wb.create_sheet("Hồ sơ"), ["Mã", "Nhóm", "Thu nhập/tháng", "Ngày nhận tiền", "Chi thiết yếu/tháng"],
      people, {"C": "#,##0", "E": "#,##0"})
sheet(wb.create_sheet("Khoản nợ"),
      ["Mã", "Loại", "Bên cho vay", "Tên khoản", "Số tiền thực nhận (đã trừ phí) / giá món hàng", "Số kỳ", "Tiền mỗi kỳ",
       "Ngày đến hạn (1–31)", "Mục đích", "Kỳ đã trả xong (không tính kỳ đang trễ)", "Đang trễ hạn?",
       "Kiểu trả (trống = Trả đều)"], items, {"E": "#,##0", "G": "#,##0"})
sheet(wb.create_sheet("Đáp án"),
      ["Mã", "Số khoản đang trả", "Tổng trả/tháng", "DSR", "Lãi thật cao nhất", "Dồn hạn trước lương",
       "R01", "R02", "R03", "R04", "R05", "R07", "R08", "Mức tổng"], labels,
      {"C": "#,##0", "D": "0.0%", "E": "0.0%", "F": "0.0%"})
wb.save(OUT)

from collections import Counter
print("people", len(people), "items", len(items), "with debt", len({r[0] for r in items}))
print("overall", Counter(l[-1] for l in labels))
for j, code in enumerate(["R01", "R02", "R03", "R04", "R05", "R07", "R08"]):
    print(code, Counter(l[6 + j] for l in labels))
