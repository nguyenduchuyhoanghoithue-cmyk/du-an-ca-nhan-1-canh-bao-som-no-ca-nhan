"""Build V0 Google Sheets template for personal debt early-warning (EWS).
Usage: python build.py out.xlsx [--test T01..T09|T11|T12|T14..T16]  (nạp ca kiểm thử từ cases.py để đối chiếu)"""
import sys, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

# Ngưỡng + trạng thái quy tắc đọc từ rules.json (nguồn duy nhất, D04)
RULES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json"), encoding="utf-8"))
MSG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "messages.json"), encoding="utf-8"))  # câu nhắn (D09)
T = RULES["nguong"]
DM, NHOM = RULES["danh_muc"], RULES["nhom"]  # D06: danh mục + nhóm cũng từ rules.json
IN = lambda ref, vals: f'(SUMPRODUCT(--EXACT({ref},{{{",".join(chr(34) + v + chr(34) for v in vals)}}}))>0)'  # EXACT: phân biệt hoa/thường như oracle; SUMPRODUCT ép tính mảng — Google Sheets không tự mở rộng mảng trong OR(EXACT(...)) (L21)

N = 30  # obligation rows
FIRST, LAST = 5, 5 + N - 1
NC = 10  # thẻ tín dụng (D12)
CF, CL = 5, 5 + NC - 1
BLUE = Font(color="1F4E99")
BOLD = Font(bold=True)
HEAD = PatternFill("solid", fgColor="DDE4EE")
INP = PatternFill("solid", fgColor="FFF8E1")
RED = PatternFill("solid", fgColor="F4C7C3")
YEL = PatternFill("solid", fgColor="FCE8B2")
ORG = PatternFill("solid", fgColor="F9CB9C")  # Cam (D08)
GRN = PatternFill("solid", fgColor="D9EAD3")
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
GRAY0 = PatternFill("solid", fgColor="F2F2F2")
VND = '#,##0'
PCT = '0.0%'

wb = Workbook()

# ---------- Hướng dẫn ----------
g = wb.active
g.title = "Hướng dẫn"
lines = [
    ("CẢNH BÁO SỚM NỢ CÁ NHÂN — bản thử V0", Font(bold=True, size=14)),
    ("", None),
    ("Cách dùng (khoảng 10 phút):", BOLD),
    ("1. Vào File → Tạo bản sao để có file riêng. Đừng nhập vào file gốc.", None),
    ("2. Sheet 'Hồ sơ': nhập thu nhập mỗi tháng và ngày nhận tiền.", None),
    ("3. Sheet 'Khoản nợ': mỗi khoản đang phải trả dần hoặc phải trả lại là 1 dòng.", None),
    ("   Chỉ nhập các ô nền vàng. Các cột nền xám tự tính, đừng sửa.", None),
    ("   KHÔNG nhập chi tiêu thường ngày (ăn uống, đi lại...).", None),
    ("   Kỳ đã trả = số kỳ đã đóng đủ tiền. Kỳ đang trễ chưa đóng thì không tính, chọn 'Đang trễ hạn: Có'.", None),
    ("   Số tiền nhận = tiền thực vào tay sau khi trừ phí trả một lần (phí chuyển đổi trả góp 0%,", None),
    ("   bảo hiểm khoản vay, phí giải ngân). Ví dụ trả góp 0% 1,8tr, phí 5% → nhập 1.710.000.", None),
    ("   Vay mà mỗi tháng chỉ trả tiền lãi, cuối kỳ trả lại nguyên gốc: cột T chọn 'Trả lãi, gốc cuối kỳ',", None),
    ("   cột 'Tiền mỗi kỳ' nhập tiền lãi mỗi tháng. Bỏ trống cột T = trả đều (mỗi kỳ gồm cả gốc lẫn lãi).", None),
    ("   Thẻ tín dụng còn dư nợ (trả tối thiểu / trả dần): nhập ở sheet 'Thẻ tín dụng', không nhập ở 'Khoản nợ'.", None),
    ("   Lấy dư nợ và tiền lãi trên sao kê gần nhất; hệ thống tự tính lãi thật và số tháng trả hết.", None),
    ("4. Xem sheet 'Cảnh báo' để biết mức rủi ro Xanh / Vàng / Cam / Đỏ.", None),
    ("   Ngưỡng ở sheet 'Hồ sơ' (cột B) bạn tự chỉnh được trong khoảng cho phép, trừ 2 ngưỡng theo luật.", None),
    ("   Sheet 'Cảnh báo' luôn hiện thêm mức theo ngưỡng gợi ý để bạn so sánh.", None),
    ("5. Trả lời 7 câu ở sheet 'Góp ý' rồi gửi lại cho người khảo sát.", None),
    ("", None),
    ("Ví dụ 1 dòng nhập:", BOLD),
    ("Loại: Trả góp | Bên cho vay: Tổ chức tín dụng/Công ty tài chính | Tên: Trả góp điện thoại", None),
    ("Số tiền thực nhận: 3.000.000 | Số kỳ: 6 | Tiền mỗi kỳ: 550.000 | Ngày đến hạn: 5", None),
    ("Mục đích: Mua sắm | Kỳ đã trả: 2 | Đang trễ hạn: Không", None),
    ("", None),
    ("Riêng tư:", BOLD),
    ("Thu nhập và nợ là thông tin nhạy cảm. Bạn có thể nhập số làm tròn hoặc gần đúng.", None),
    ("Không cần gửi file; chỉ cần gửi ảnh sheet 'Cảnh báo' và phần 'Góp ý' nếu bạn muốn.", None),
    ("", None),
    ("Lưu ý: đây là công cụ tham khảo, không phải tư vấn tài chính hay pháp lý.", Font(italic=True)),
]
for i, (t, f) in enumerate(lines, 1):
    c = g.cell(i, 1, t)
    if f: c.font = f
g.column_dimensions["A"].width = 100

# ---------- Hồ sơ ----------
h = wb.create_sheet("Hồ sơ")
h["A1"] = "HỒ SƠ"; h["A1"].font = Font(bold=True, size=13)
h["A2"] = "Ô nền vàng là ô nhập. Ngưỡng (cột B) bạn tự chỉnh trong khoảng cho phép; ngưỡng theo luật bị khóa (D07)."
h["A2"].font = Font(italic=True, color="666666")
prof = [
    ("Thu nhập mỗi tháng (VND)", VND, "Lương + tiền gia đình gửi + làm thêm"),
    ("Ngày nhận tiền trong tháng (1–31)", "0", ""),
    ("Chi thiết yếu mỗi tháng (VND, không bắt buộc)", VND, "Ăn ở, đi lại, học phí"),
]
NG = {  # nhãn, định dạng, ghi chú — thứ tự dòng = thứ tự khóa trong rules.json (verify_sheet dùng chung)
    "dsr_vang": ("Ngưỡng Vàng — tỷ lệ trả nợ/thu nhập", PCT, "R01"),
    "dsr_cam": ("Ngưỡng Cam — tỷ lệ trả nợ/thu nhập", PCT, "R01"),
    "dsr_do": ("Ngưỡng Đỏ — tỷ lệ trả nợ/thu nhập", PCT, "R01 (tham chiếu trần DSTI 50%, ECB)"),
    "apr_vang": ("Ngưỡng Vàng — lãi suất thật/năm", PCT, "R03"),
    "apr_cam": ("Ngưỡng Cam — lãi suất thật/năm", PCT, "R03"),
    "apr_do": ("Ngưỡng Đỏ — lãi suất thật/năm", PCT, "R03"),
    "apr_tran_dan_su": ("Trần lãi dân sự (bên không phải TCTD)", PCT, "R04 — Điều 468 BLDS, khóa"),
    "apr_do_ngoai_tctd": ("Ngưỡng Đỏ — lãi bên không phải TCTD", PCT, "R04 — gấp 5 lần trần, Điều 201 BLHS, khóa"),
    "don_han_vang": ("Ngưỡng Vàng — dồn hạn trước ngày lương", PCT, "R05"),
    "don_han_cam": ("Ngưỡng Cam — dồn hạn trước ngày lương", PCT, "R05"),
    "don_han_so_ngay": ("Số ngày tính dồn hạn trước ngày lương", "0", "R05"),
    "khoan_nho_tien_ky": ("Khoản nhỏ = tiền mỗi kỳ dưới (VND)", VND, "R02"),
    "khoan_nho_so_khoan": ("Số khoản nhỏ tối thiểu để cảnh báo", "0", "R02"),
    "the_so_thang_vang": ("Thẻ tín dụng: số tháng trả hết tối đa trước khi báo Vàng", "0", "R09 (D12)"),
}
assert list(NG) == list(T)
for c, t in enumerate(["Mục", "Của bạn", "Gợi ý", "Khoảng cho phép", "Kiểm tra", "Ghi chú"], 1):
    x = h.cell(3, c, t); x.font = BOLD; x.fill = HEAD; x.border = BOX
for i, (lab, fmt, note) in enumerate(prof, 4):
    h.cell(i, 1, lab).border = BOX
    v = h.cell(i, 2); v.fill = INP; v.font = BLUE; v.number_format = fmt; v.border = BOX
    h.cell(i, 6, note).border = BOX
NG_FIRST = 7
P = {"inc": "'Hồ sơ'!$B$4", "pay": "'Hồ sơ'!$B$5", "ess": "'Hồ sơ'!$B$6"}
G = {}  # ngưỡng gợi ý dạng hằng trong công thức (cột "Theo gợi ý")
num = lambda v: repr(float(v)) if isinstance(v, float) else str(v)
row_of = {key: NG_FIRST + i for i, key in enumerate(T)}
for key, i in row_of.items():
    lab, fmt, note = NG[key]
    P[key] = f"'Hồ sơ'!$B${i}"; G[key] = num(T[key])
    locked = key in RULES["khoa"]
    h.cell(i, 1, lab).border = BOX
    v = h.cell(i, 2, T[key]); v.number_format = fmt; v.border = BOX
    v.fill, v.font = (GRAY0, Font(color="666666")) if locked else (INP, BLUE)
    c = h.cell(i, 3, T[key]); c.number_format = fmt; c.border = BOX; c.font = Font(color="666666")
    if locked:
        h.cell(i, 4, "Khóa (theo luật)").border = BOX
        chk = f'=IF(B{i}=C{i},"OK","Ngưỡng luật — không sửa")'
        lo = hi = T[key]
    else:
        lo, hi = RULES["khoang"][key]
        show = (lambda x: f"{x:.0%}") if fmt == PCT else (lambda x: f"{x:,.0f}".replace(",", "."))
        h.cell(i, 4, f"{show(lo)} – {show(hi)}").border = BOX
        cond = [f"ISNUMBER(B{i})", f"B{i}>={num(lo)}", f"B{i}<={num(hi)}"]
        if key in RULES["so_nguyen"]: cond.append(f"INT(B{i})=B{i}")
        for chain in RULES["thu_tu"]:
            if key in chain:
                j = chain.index(key)
                if j > 0: cond.append(f"B{i}>B{row_of[chain[j - 1]]}")
                if j < len(chain) - 1: cond.append(f"B{i}<B{row_of[chain[j + 1]]}")
        chk = f'=IF(AND({",".join(cond)}),"OK","Ngoài khoảng / sai thứ tự Vàng < Cam < Đỏ")'
    h.cell(i, 5, chk).border = BOX
    h.cell(i, 6, note).border = BOX
    dv = DataValidation(type="whole" if key in RULES["so_nguyen"] else "decimal", operator="between",
                        formula1=num(lo), formula2=num(hi), showErrorMessage=True,
                        error="Ngưỡng theo luật, không sửa được" if locked else "Ngoài khoảng cho phép (cột D)")
    h.add_data_validation(dv); dv.add(f"B{i}")
NG_LAST = NG_FIRST + len(T) - 1
NG_CHK = f"'Hồ sơ'!$E${NG_FIRST}:$E${NG_LAST}"
for col, wd in zip("ABCDEF", (44, 14, 12, 18, 24, 44)): h.column_dimensions[col].width = wd
h[f"A{NG_LAST + 2}"] = f"Bộ quy tắc phiên bản {RULES['phien_ban']} (hiệu lực {RULES['ngay_hieu_luc']})"
h[f"A{NG_LAST + 2}"].font = Font(italic=True, color="666666")
dvp = DataValidation(type="whole", operator="between", formula1="1", formula2="31",
                     showErrorMessage=True, error="Nhập số ngày từ 1 đến 31")
h.add_data_validation(dvp); dvp.add("B5")
dvi = DataValidation(type="decimal", operator="greaterThan", formula1="0",
                     showErrorMessage=True, error="Thu nhập phải lớn hơn 0")
h.add_data_validation(dvi); dvi.add("B4")

# ---------- Khoản nợ ----------
k = wb.create_sheet("Khoản nợ")
k["A1"] = "CÁC KHOẢN NỢ / TRẢ DẦN ĐANG CÓ"; k["A1"].font = Font(bold=True, size=13)
k["A2"] = "Nhập cột B–K và T (nền vàng). Cột L–S, U tự tính. Mỗi khoản 1 dòng, trả theo tháng."
k["A2"].font = Font(italic=True, color="666666")
cols = ["STT", "Loại", "Bên cho vay", "Tên khoản", "Số tiền thực nhận (đã trừ phí) / giá món hàng",
        "Số kỳ", "Tiền mỗi kỳ", "Ngày đến hạn (1–31)", "Mục đích", "Kỳ đã trả xong (không tính kỳ đang trễ)",
        "Đang trễ hạn?",
        "Kỳ còn lại", "Còn phải trả", "Tổng chi phí vay", "Lãi suất thật/năm",
        "Hạn sát ngày lương?", "Mức", "Lý do", "Sát lương (theo ngưỡng gợi ý)",
        "Kiểu trả (bỏ trống = Trả đều)", "Tiền phải trả kỳ tới"]
widths = [5, 18, 30, 24, 16, 8, 14, 11, 16, 9, 11, 9, 14, 14, 13, 12, 8, 46, 12, 20, 14]
for c, (t, w) in enumerate(zip(cols, widths), 1):
    x = k.cell(4, c, t); x.font = BOLD; x.fill = HEAD; x.border = BOX
    x.alignment = Alignment(wrap_text=True, vertical="center")
    k.column_dimensions[x.column_letter].width = w
k.row_dimensions[4].height = 45
GRAY = PatternFill("solid", fgColor="F2F2F2")
for r in range(FIRST, LAST + 1):
    k.cell(r, 1, r - FIRST + 1)
    for c in (*range(2, 12), 20):  # B–K + T kiểu trả (D15)
        x = k.cell(r, c); x.fill = INP; x.font = BLUE; x.border = BOX
    for c in (5, 7): k.cell(r, c).number_format = VND
    e = f'COUNTA($B{r}:$K{r})=0'  # L01: dòng trống thật mới bỏ qua; thiếu tên vẫn tính
    miss = f'COUNTA($B{r},$C{r},$E{r},$F{r},$G{r},$H{r},$I{r})<7'  # thiếu trường bắt buộc để tính
    goc = IN(f"T{r}", NHOM["goc_cuoi_ky"])  # D15: trả lãi, gốc cuối kỳ
    low = f'AND(NOT({goc}),F{r}*G{r}<E{r})'  # L03 / T11: tổng phải trả < số tiền nhận (gốc cuối kỳ: gốc trả riêng)
    bad = (f'OR(NOT({IN(f"B{r}", DM["loai"])}),NOT({IN(f"C{r}", DM["ben_cho_vay"])}),'  # L18: giá trị ngoài danh mục
           f'NOT({IN(f"I{r}", DM["muc_dich"])}),AND(K{r}<>"",NOT({IN(f"K{r}", DM["dang_tre_han"])})),'
           f'AND(T{r}<>"",NOT({IN(f"T{r}", DM["kieu_tra"])})))')
    notT = f'NOT({IN(f"C{r}", NHOM["tctd"])})'
    x = f'OR({e},{miss},{bad},{low})'  # dòng không tính → loại khỏi tổng; mức tổng báo "Kiểm tra lại dữ liệu"
    f = {
        12: f'=IF({x},"",MAX(F{r}-J{r},0))',
        13: f'=IF({x},"",L{r}*G{r}+IF(AND({goc},L{r}>0),E{r},0))',
        14: f'=IF({x},"",IF({goc},F{r}*G{r},F{r}*G{r}-E{r}))',
        15: f'=IF({x},"",IF({goc},(1+G{r}/E{r})^12-1,IF(F{r}*G{r}=E{r},0,(1+RATE(F{r},-G{r},E{r}))^12-1)))',
        21: f'=IF({x},"",G{r}+IF(AND({goc},L{r}=1),E{r},0))',  # tiền kỳ tới (công thức 8)
        16: f'=IF({x},"",IF(AND(MOD({P["pay"]}-H{r},30)>=1,MOD({P["pay"]}-H{r},30)<={P["don_han_so_ngay"]}),"Có","Không"))',
        19: f'=IF({x},"",IF(AND(MOD({P["pay"]}-H{r},30)>=1,MOD({P["pay"]}-H{r},30)<={G["don_han_so_ngay"]}),"Có","Không"))',
        17: (f'=IF({e},"",IF({miss},"Thiếu dữ liệu",IF(OR({bad},{low}),"Sai số liệu",'
             f'IF(L{r}=0,"Xong",IF(OR({IN(f"I{r}", NHOM["vay_tra_no"])},{IN(f"K{r}", NHOM["tre_han"])},O{r}>={P["apr_do"]},'
             f'AND({notT},O{r}>={P["apr_do_ngoai_tctd"]})),"Đỏ",IF(O{r}>={P["apr_cam"]},"Cam",'
             f'IF(OR(O{r}>={P["apr_vang"]},AND({notT},O{r}>{P["apr_tran_dan_su"]})),"Vàng","Xanh")))))))'),
        18: (f'=IF({e},"",IF({miss},"Cần nhập đủ: loại, bên cho vay, số tiền nhận, số kỳ, tiền mỗi kỳ, ngày đến hạn, mục đích.",'
             f'IF({bad},"Có ô loại / bên cho vay / mục đích / trễ hạn ngoài danh sách: chọn lại từ ô thả xuống.",'
             f'IF({low},"Tổng phải trả nhỏ hơn số tiền nhận: kiểm tra lại số tiền nhận / tiền mỗi kỳ.",'
             f'IF(L{r}=0,"",TRIM('
             f'IF({IN(f"K{r}", NHOM["tre_han"])},"Trễ hạn (R08). ","")&'
             f'IF({IN(f"I{r}", NHOM["vay_tra_no"])},"Vay để trả nợ khác (R07). ","")&'
             f'IF(O{r}>={P["apr_vang"]},"Lãi thật "&TEXT(O{r},"0%")&"/năm (R03). ","")&'
             f'IF(AND({notT},O{r}>{P["apr_tran_dan_su"]}),"Bên cho vay không phải TCTD, lãi vượt trần 20% (R04). ","")&'
             f'IF(P{r}="Có","Hạn sát ngày lương (R05).","")))))))'),
    }
    for c, fx in f.items():
        x = k.cell(r, c, fx); x.fill = GRAY; x.border = BOX
    for c in (13, 14, 21): k.cell(r, c).number_format = VND
    k.cell(r, 15).number_format = PCT
    k.cell(r, 18).alignment = Alignment(wrap_text=True)
k.freeze_panes = "E5"
rng = lambda col: f"{col}{FIRST}:{col}{LAST}"
for col, key in [("B", "loai"), ("C", "ben_cho_vay"), ("I", "muc_dich"), ("K", "dang_tre_han"), ("T", "kieu_tra")]:
    dv = DataValidation(type="list", formula1='"' + ",".join(DM[key]) + '"', showErrorMessage=True,
                        error="Chọn trong danh sách")
    k.add_data_validation(dv); dv.add(rng(col))
for col, lo in [("E", "1"), ("G", "1")]:
    dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1=lo,
                        showErrorMessage=True, error="Phải là số dương")
    k.add_data_validation(dv); dv.add(rng(col))
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="120",
                    showErrorMessage=True, error="Số kỳ từ 1 đến 120")
k.add_data_validation(dv); dv.add(rng("F"))
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="31",
                    showErrorMessage=True, error="Ngày từ 1 đến 31")
k.add_data_validation(dv); dv.add(rng("H"))
dv = DataValidation(type="whole", operator="between", formula1="0", formula2="120",
                    showErrorMessage=True, error="Kỳ đã trả từ 0 trở lên")
k.add_data_validation(dv); dv.add(rng("J"))
for word, fill in [("Đỏ", RED), ("Cam", ORG), ("Vàng", YEL), ("Xanh", GRN), ("Thiếu dữ liệu", YEL), ("Sai số liệu", RED)]:
    k.conditional_formatting.add(rng("Q"), FormulaRule(formula=[f'$Q{FIRST}="{word}"'], fill=fill))

# ---------- Thẻ tín dụng (D12) ----------
tc = wb.create_sheet("Thẻ tín dụng")
tc["A1"] = "THẺ TÍN DỤNG CÒN DƯ NỢ"; tc["A1"].font = Font(bold=True, size=13)
tc["A2"] = "Nhập cột B–G theo sao kê gần nhất. Cột H–M tự tính. Thẻ đã trả hết thì để trống."
tc["A2"].font = Font(italic=True, color="666666")
ccols = ["STT", "Tên thẻ", "Dư nợ sao kê", "Tiền lãi trên sao kê", "Số tiền định trả mỗi tháng",
         "Ngày đến hạn (1–31)", "Đang trễ hạn?", "Lãi suất thật/năm", "Số tháng trả hết",
         "Hạn sát ngày lương?", "Mức", "Lý do", "Sát lương (theo ngưỡng gợi ý)"]
for c, (t, wd) in enumerate(zip(ccols, [5, 22, 15, 14, 15, 11, 11, 13, 13, 12, 8, 46, 12]), 1):
    x = tc.cell(4, c, t); x.font = BOLD; x.fill = HEAD; x.border = BOX
    x.alignment = Alignment(wrap_text=True, vertical="center")
    tc.column_dimensions[x.column_letter].width = wd
tc.row_dimensions[4].height = 45
for r in range(CF, CL + 1):
    tc.cell(r, 1, r - CF + 1)
    for c in range(2, 8):
        x = tc.cell(r, c); x.fill = INP; x.font = BLUE; x.border = BOX
    for c in (3, 4, 5): tc.cell(r, c).number_format = VND
    e = f'COUNTA($B{r}:$G{r})=0'
    miss = f'COUNTA($C{r},$E{r},$F{r})<3'
    bad = (f'IFERROR(OR(N(C{r})<=0,N(D{r})<0,N(D{r})>=N(C{r}),N(E{r})<=0,NOT(ISNUMBER(F{r})),F{r}<>INT(F{r}),F{r}<1,F{r}>31,'
           f'AND(G{r}<>"",NOT({IN(f"G{r}", DM["dang_tre_han"])}))),TRUE)')
    x = f'OR({e},{miss},{bad})'
    late = IN(f"G{r}", NHOM["tre_han"])
    f = {
        8: f'=IF({x},"",(1+N(D{r})/C{r})^12-1)',
        9: (f'=IF({x},"",IF(E{r}<=N(D{r}),"Không trả hết",IF(N(D{r})=0,ROUNDUP(C{r}/E{r},0),'
            f'ROUNDUP(-LN(1-N(D{r})/E{r})/LN(1+N(D{r})/C{r}),0))))'),
        10: f'=IF({x},"",IF(AND(MOD({P["pay"]}-F{r},30)>=1,MOD({P["pay"]}-F{r},30)<={P["don_han_so_ngay"]}),"Có","Không"))',
        13: f'=IF({x},"",IF(AND(MOD({P["pay"]}-F{r},30)>=1,MOD({P["pay"]}-F{r},30)<={G["don_han_so_ngay"]}),"Có","Không"))',
        11: (f'=IF({e},"",IF({miss},"Thiếu dữ liệu",IF({bad},"Sai số liệu",'
             f'IF(OR({late},I{r}="Không trả hết",H{r}>={P["apr_do"]}),"Đỏ",IF(H{r}>={P["apr_cam"]},"Cam",'
             f'IF(OR(H{r}>={P["apr_vang"]},I{r}>{P["the_so_thang_vang"]}),"Vàng","Xanh"))))))'),
        12: (f'=IF({e},"",IF({miss},"Cần nhập đủ: dư nợ, số tiền trả mỗi tháng, ngày đến hạn.",'
             f'IF({bad},"Số liệu sai: dư nợ và tiền trả phải > 0, tiền lãi từ 0 và nhỏ hơn dư nợ, ngày 1–31.",TRIM('
             f'IF({late},"Trễ hạn (R08). ","")&'
             f'IF(I{r}="Không trả hết","Tiền trả không đủ tiền lãi, nợ không giảm (R09). ",'
             f'IF(I{r}>{P["the_so_thang_vang"]},"Cần "&I{r}&" tháng mới trả hết (R09). ",""))&'
             f'IF(H{r}>={P["apr_vang"]},"Lãi thật "&TEXT(H{r},"0%")&"/năm (R03). ","")&'
             f'IF(J{r}="Có","Hạn sát ngày lương (R05).","")))))'),
    }
    for c, fx in f.items():
        x = tc.cell(r, c, fx); x.fill = GRAY; x.border = BOX
    tc.cell(r, 8).number_format = PCT
    tc.cell(r, 12).alignment = Alignment(wrap_text=True)
crng = lambda col: f"{col}{CF}:{col}{CL}"
for col, lo, op in [("C", "1", "greaterThanOrEqual"), ("D", "0", "greaterThanOrEqual"), ("E", "1", "greaterThanOrEqual")]:
    dv = DataValidation(type="decimal", operator=op, formula1=lo, showErrorMessage=True, error="Phải là số không âm")
    tc.add_data_validation(dv); dv.add(crng(col))
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="31", showErrorMessage=True, error="Ngày từ 1 đến 31")
tc.add_data_validation(dv); dv.add(crng("F"))
dv = DataValidation(type="list", formula1='"' + ",".join(DM["dang_tre_han"]) + '"', showErrorMessage=True, error="Chọn trong danh sách")
tc.add_data_validation(dv); dv.add(crng("G"))
for word, fill in [("Đỏ", RED), ("Cam", ORG), ("Vàng", YEL), ("Xanh", GRN), ("Thiếu dữ liệu", YEL), ("Sai số liệu", RED)]:
    tc.conditional_formatting.add(crng("K"), FormulaRule(formula=[f'$K{CF}="{word}"'], fill=fill))

# ---------- Cảnh báo ----------
w = wb.create_sheet("Cảnh báo")
w["A1"] = "BẢNG CẢNH BÁO"; w["A1"].font = Font(bold=True, size=13)
K = lambda col: f"'Khoản nợ'!${col}${FIRST}:${col}${LAST}"
TH = lambda col: f"'Thẻ tín dụng'!${col}${CF}:${col}${CL}"
w["A3"] = "MỨC TỔNG"; w["A3"].font = BOLD
# L02: chưa có thu nhập hoặc có dòng thiếu/sai thì không được ra màu (tránh Xanh sai)
def worst(ref):  # mức nặng nhất trong vùng, theo thứ tự trong rules.json (D08)
    out = '"Xanh"'
    for m in RULES["muc"][1:]:
        out = f'IF(COUNTIF({ref},"{m}")>0,"{m}",{out})'
    return out


w["B3"] = (f'=IF(N({P["inc"]})<=0,"Chưa nhập thu nhập",'
           f'IF(COUNTIF({NG_CHK},"<>OK")>0,"Kiểm tra lại ngưỡng",'
           f'IF(COUNTIF({K("Q")},"Thiếu dữ liệu")+COUNTIF({K("Q")},"Sai số liệu")'
           f'+COUNTIF({TH("K")},"Thiếu dữ liệu")+COUNTIF({TH("K")},"Sai số liệu")>0,"Kiểm tra lại dữ liệu",'
           f'{worst("C15:C23")})))')
w["B3"].font = Font(bold=True, size=14)
w["C3"] = (f'=IF(B3="Chưa nhập thu nhập","Nhập thu nhập ở sheet Hồ sơ.",'
           f'IF(B3="Kiểm tra lại ngưỡng","Có ngưỡng ngoài khoảng cho phép ở sheet Hồ sơ (xem cột Kiểm tra).",'
           f'IF(B3="Kiểm tra lại dữ liệu","Có dòng thiếu hoặc sai số liệu ở sheet Khoản nợ hoặc Thẻ tín dụng (xem cột Mức).","")))')
w["A4"] = "Theo ngưỡng gợi ý"; w["A4"].font = BOLD
w["B4"] = f'=IF(OR(B3="Chưa nhập thu nhập",B3="Kiểm tra lại ngưỡng",B3="Kiểm tra lại dữ liệu"),"",{worst("D15:D23")})'
w["C4"] = (f"=IF(SUMPRODUCT(--('Hồ sơ'!$B${NG_FIRST}:$B${NG_LAST}<>'Hồ sơ'!$C${NG_FIRST}:$C${NG_LAST}))>0,"
           '"Đang dùng ngưỡng tự đặt","")')
w["C4"].font = Font(italic=True, color="C00000")
w["C3"].font = Font(italic=True, color="C00000")
metrics = [
    ("Số khoản đang trả", f'=COUNTIF({K("L")},">0")+COUNT({TH("H")})', "0"),
    ("Tổng phải trả mỗi tháng", f'=SUMIFS({K("U")},{K("L")},">0")+SUMPRODUCT(--ISNUMBER({TH("H")}),{TH("E")})', VND),
    ("Tỷ lệ trả nợ / thu nhập (DSR)", f'=IF({P["inc"]}>0,B6/{P["inc"]},0)', PCT),
    ("Còn lại sau trả nợ (và chi thiết yếu)", f'={P["inc"]}-N({P["ess"]})-B6', VND),
    ("Tổng còn phải trả", f'=SUM({K("M")})+SUMPRODUCT(--ISNUMBER({TH("H")}),{TH("C")})', VND),
    ("Lãi suất thật cao nhất/năm", f'=MAX(IF(COUNTIF({K("L")},">0")=0,0,_xlfn.MAXIFS({K("O")},{K("L")},">0")),MAX({TH("H")}))', PCT),
    ("Khoản nhỏ đang mở", f'=COUNTIFS({K("U")},"<"&{P["khoan_nho_tien_ky"]},{K("L")},">0")', "0"),
    ("Tiền đến hạn ngay trước lương / thu nhập",
     f'=IF({P["inc"]}>0,(SUMIFS({K("U")},{K("P")},"Có",{K("L")},">0")+SUMIFS({TH("E")},{TH("J")},"Có"))/{P["inc"]},0)', PCT),
]
for i, (lab, fx, fmt) in enumerate(metrics, 5):
    w.cell(i, 1, lab).border = BOX
    x = w.cell(i, 2, fx); x.number_format = fmt; x.border = BOX
nonT = "".join(f'{K("C")},"<>{v}",' for v in NHOM["tctd"]) + f'{K("L")},">0"'
cnt = lambda col, grp: "+".join(f'COUNTIFS({K(col)},"{v}",{K("L")},">0")' for v in NHOM[grp])
cnt_the = "".join(f'+COUNTIFS({TH("G")},"{v}",{TH("H")},">=0")' for v in NHOM["tre_han"])  # thẻ hợp lệ: H là số
for c, t in enumerate(["Mã", "Quy tắc", "Theo ngưỡng của bạn", "Theo ngưỡng gợi ý", "Lời nhắn"], 1):
    x = w.cell(14, c, t); x.font = BOLD; x.fill = HEAD; x.border = BOX; x.alignment = Alignment(wrap_text=True)


def rule_fx(t, near_col, near_card):
    """Công thức 8 quy tắc theo bộ ngưỡng t (ô tham chiếu hoặc hằng); near_col = cột 'sát lương' tương ứng."""
    nsmall = f'COUNTIFS({K("U")},"<"&{t["khoan_nho_tien_ky"]},{K("L")},">0")'
    smallsum = f'SUMIFS({K("M")},{K("U")},"<"&{t["khoan_nho_tien_ky"]},{K("L")},">0")'
    bunch = f'IF({P["inc"]}>0,(SUMIFS({K("U")},{K(near_col)},"Có",{K("L")},">0")+SUMIFS({TH("E")},{TH(near_card)},"Có"))/{P["inc"]},0)'
    many, big = f'{nsmall}>={t["khoan_nho_so_khoan"]}', f'{smallsum}>={P["inc"]}'
    return {
        "R01": f'=IF(B7>={t["dsr_do"]},"Đỏ",IF(B7>={t["dsr_cam"]},"Cam",IF(B7>={t["dsr_vang"]},"Vàng","Xanh")))',
        "R02": f'=IF({nsmall}=0,"Xanh",IF(AND({many},{big}),"Cam",IF(OR({many},{big}),"Vàng","Xanh")))',
        "R03": f'=IF(B10>={t["apr_do"]},"Đỏ",IF(B10>={t["apr_cam"]},"Cam",IF(B10>={t["apr_vang"]},"Vàng","Xanh")))',
        "R04": (f'=IF(COUNTIFS({nonT},{K("O")},">="&{t["apr_do_ngoai_tctd"]})>0,"Đỏ",'
                f'IF(COUNTIFS({nonT},{K("O")},">"&{t["apr_tran_dan_su"]})>0,"Vàng","Xanh"))'),
        "R05": f'=IF({bunch}>={t["don_han_cam"]},"Cam",IF({bunch}>={t["don_han_vang"]},"Vàng","Xanh"))',
        "R06": '="Chưa áp dụng"',
        "R07": f'=IF({cnt("I", "vay_tra_no")}>0,"Đỏ","Xanh")',
        "R08": f'=IF({cnt("K", "tre_han")}{cnt_the}>0,"Đỏ","Xanh")',
        "R09": (f'=IF(COUNTIF({TH("I")},"Không trả hết")>0,"Đỏ",'
                f'IF(MAX({TH("I")})>{t["the_so_thang_vang"]},"Vàng","Xanh"))'),
    }


FX_USER, FX_GOI_Y = rule_fx(P, "P", "J"), rule_fx(G, "S", "M")
CTX = {"dsr": 'TEXT($B$7,"0%")', "apr": 'TEXT($B$10,"0%")', "don_han": 'TEXT($B$12,"0%")', "so_khoan_nho": 'TEXT($B$11,"0")',
       "so_thang": f'TEXT(MAX({TH("I")}),"0")'}


def msg_fx(code, lv):
    """Lời nhắn = câu số 1 của ô (quy tắc, mức theo ngưỡng người dùng); Đỏ nối dòng trợ giúp (D09)."""
    def one(level):
        t = MSG["cau"][code][level][0] + (" " + MSG["tro_giup"] if level == "Đỏ" else "")
        q = '"' + t.replace('"', '""') + '"'
        for k in MSG["cho_trong"][code]:
            q = f'SUBSTITUTE({q},"{{{k}}}",{CTX[k]})'
        return q
    out = '""'
    for level in RULES["muc"][1:]:  # Vàng → Cam → Đỏ, mức nặng bọc ngoài
        if level in MSG["cau"].get(code, {}):
            out = f'IF({lv}="{level}",{one(level)},{out})'
    return f'=IF(OR($B$3="Chưa nhập thu nhập",$B$3="Kiểm tra lại ngưỡng",$B$3="Kiểm tra lại dữ liệu"),"",{out})'

rules = [
    ("R01", "Tỷ lệ trả nợ / thu nhập quá cao"),
    ("R02", "Nhiều khoản nhỏ cộng dồn (đủ số khoản tối thiểu, hoặc tổng còn lại ≥ 1 tháng thu nhập; đủ cả hai = Cam)"),
    ("R03", "Lãi suất thật cao"),
    ("R04", "Vay cá nhân/không rõ nguồn, lãi vượt trần 20%/năm"),
    ("R05", "Nhiều khoản đến hạn ngay trước ngày lương"),
    ("R06", "Nợ tăng 3 tháng liên tiếp (cần dữ liệu nhiều tháng — chưa áp dụng ở V0)"),
    ("R07", "Vay để trả khoản khác"),
    ("R08", "Đang trễ hạn (cả thẻ tín dụng)"),
    ("R09", "Thẻ tín dụng: trả không đủ tiền lãi, hoặc trả hết quá lâu"),
]
for i, (code, lab) in enumerate(rules, 15):
    on = RULES["quy_tac"][code]["ap_dung"]
    w.cell(i, 1, code).border = BOX
    x = w.cell(i, 2, lab); x.border = BOX; x.alignment = Alignment(wrap_text=True)
    w.cell(i, 3, FX_USER[code] if on else '="Chưa áp dụng"').border = BOX
    w.cell(i, 4, FX_GOI_Y[code] if on else '="Chưa áp dụng"').border = BOX
    x = w.cell(i, 5, msg_fx(code, f"C{i}") if on else ""); x.border = BOX; x.alignment = Alignment(wrap_text=True)
for word, fill in [("Đỏ", RED), ("Cam", ORG), ("Vàng", YEL), ("Xanh", GRN)]:
    for ref, f0 in [("C15:D23", "C15"), ("B3", "$B$3"), ("B4", "$B$4")]:
        w.conditional_formatting.add(ref, FormulaRule(formula=[f'{f0}="{word}"'], fill=fill))
w.conditional_formatting.add("B3", FormulaRule(formula=['OR($B$3="Chưa nhập thu nhập",$B$3="Kiểm tra lại ngưỡng",$B$3="Kiểm tra lại dữ liệu")'], fill=YEL))
w["A25"] = ("Đỏ: nên dừng vay thêm và ưu tiên trả khoản lãi cao nhất. Nếu bị đe dọa đòi nợ, "
            "liên hệ công an hoặc trợ giúp pháp lý miễn phí.")
w["A25"].font = Font(italic=True, color="666666")
w["A26"] = "Ngưỡng là giá trị tham khảo, không phải tư vấn tài chính hay pháp lý."
w["A26"].font = Font(italic=True, color="666666")
w["A27"] = f"Bộ quy tắc phiên bản {RULES['phien_ban']} (hiệu lực {RULES['ngay_hieu_luc']})."
w["A27"].font = Font(italic=True, color="666666")
w.column_dimensions["A"].width = 46; w.column_dimensions["B"].width = 60
w.column_dimensions["C"].width = 16; w.column_dimensions["D"].width = 16; w.column_dimensions["E"].width = 70

# ---------- Góp ý ----------
q = wb.create_sheet("Góp ý")
q["A1"] = "GÓP Ý (trả lời ở cột B)"; q["A1"].font = Font(bold=True, size=13)
qs = ["Mức tổng có đúng với cảm nhận của bạn về tình hình nợ không? Vì sao?",
      "Bạn có phân biệt được Vàng, Cam và Đỏ khác nhau thế nào không? (Có / Hơi hơi / Không)",
      "Bạn có sửa ngưỡng nào ở sheet 'Hồ sơ' (cột B) không? Nếu có: ngưỡng nào, đổi thành bao nhiêu, vì sao?",
      "Lời nhắn ở sheet 'Cảnh báo' đọc thấy thế nào? (Dễ chịu / Bình thường / Phiền / Sến) Câu nào thích hoặc khó chịu nhất?",
      "Trường nào khó nhập hoặc bạn không biết điền gì?",
      "Có khoản nợ nào bảng chưa có chỗ nhập không? (ví dụ: vay trả lãi trước gốc sau, phí phạt trễ hạn, trả theo tuần)",
      "Nếu có app làm việc này, bạn có dùng hằng tháng không? (Có / Có thể / Không)"]
for i, t in enumerate(qs, 3):
    a = q.cell(i, 1, t); a.alignment = Alignment(wrap_text=True); a.border = BOX
    b = q.cell(i, 2); b.fill = INP; b.border = BOX; b.alignment = Alignment(wrap_text=True)
    q.row_dimensions[i].height = 45
q.column_dimensions["A"].width = 55; q.column_dimensions["B"].width = 60

# ---------- optional test data ----------
if "--test" in sys.argv:  # nạp ca kiểm thử từ cases.py (dùng chung với test_oracle.py)
    from cases import CASES, CARDS, INCOME, PAYDAY
    t = sys.argv[sys.argv.index("--test") + 1]
    h["B4"] = INCOME; h["B5"] = PAYDAY
    for i, row in enumerate(CARDS.get(t, [])):
        for j, v in enumerate(row):
            tc.cell(CF + i, 2 + j, v)
    for i, row in enumerate(CASES.get(t, [])):
        for j, v in enumerate(row):
            k.cell(FIRST + i, 2 + j if j < 10 else 20, v)  # phần tử 11 = kieu_tra, cột T (D15)

wb.active = 1
wb.save(sys.argv[1])
