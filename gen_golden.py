"""Sinh golden.json: đáp án oracle cho engine V1 (D13, SPEC mục "Đặc tả V1", nghiệm thu W01–W02).
Bộ ca = cases.doi_chieu() (cùng bộ với verify_sheet.py) + T10 sau khi thêm khoản dự định.
Chạy: python gen_golden.py           → ghi golden.json
      python gen_golden.py --check   → thoát mã 1 nếu golden.json khác đáp án oracle hiện hành (W02)"""
import json, math, sys
from oracle import evaluate, irr_apr, kieu, the_chi_so, nguong_nguoi_dung, validate, validate_the, RULES
from loi_nhan import loi_nhan, MSG
from cases import doi_chieu, CASES, INCOME, PAYDAY, T10_NEW

OUT = "golden.json"
KHOAN = ["loai", "ben_cho_vay", "ten", "so_tien_nhan", "so_ky", "tien_moi_ky", "ngay_den_han", "muc_dich", "ky_da_tra", "dang_tre_han", "kieu_tra"]
THE = ["the_ten", "du_no_sao_ke", "tien_lai_sao_ke", "tra_moi_thang", "the_ngay_den_han", "the_tre_han"]
SO_CAU = max(len(cs) for o in MSG["cau"].values() for cs in o.values())  # mỗi ô ≥ 3 câu (D09)


def chan(inc, rows, ng, cards):
    """Loại lỗi chặn theo đúng thứ tự oracle kiểm: ngưỡng trước, rồi dữ liệu. None = hợp lệ."""
    try:
        nguong_nguoi_dung(ng)
    except ValueError:
        return "nguong"
    try:
        validate(inc, rows); validate_the(cards or [])
    except ValueError:
        return "du_lieu"
    return None


def ca(name, inc, pay, rows, ng, cards):
    g = {"ten": name,
         "dau_vao": {"ho_so": {"thu_nhap_thang": inc, "ngay_nhan_luong": pay}, "nguong": ng or {},
                     "khoan": [{k: v for k, v in zip(KHOAN, r) if k != "kieu_tra" or v is not None} for r in rows], "the": [dict(zip(THE, c)) for c in cards or []]}}
    g["bi_chan"] = chan(inc, rows, ng, cards)
    if g["bi_chan"]:
        return g
    e = evaluate(inc, pay, rows, ng, cards)
    g["apr_khoan"] = [irr_apr(r[3], r[4], r[5], kieu(r)) for r in rows]
    g["the_chi_so"] = [dict(zip(("apr", "so_thang"), the_chi_so(c[1], c[2] or 0, c[3]))) for c in cards or []]
    for t in g["the_chi_so"]:
        t["so_thang"] = None if t["so_thang"] == math.inf else t["so_thang"]  # null = không bao giờ trả hết
    g["ket_qua"] = {"so_khoan_mo": e["n_open"], "M": e["M"], "dsr": e["dsr"], "apr_max": e["maxapr"], "don_han": e["bunch"],
                    "so_khoan_nho": e["so_khoan_nho"], "so_thang": None if e["so_thang"] == math.inf else e["so_thang"],
                    "muc": e["rules"], "muc_tong": e["overall"], "muc_goi_y": e["rules_goi_y"],
                    "muc_tong_goi_y": e["overall_goi_y"], "tu_dat": e["tu_dat"]}
    g["loi_nhan"] = [loi_nhan(e, i) for i in range(SO_CAU)]
    return g


def build():
    cases = [(c[0], c[1], c[2], c[3], c[5], c[6]) for c in doi_chieu()]
    cases.append(("T10 sau khi thêm khoản dự định", INCOME, PAYDAY, CASES["T01"] + [T10_NEW], None, None))
    return {"phien_ban_quy_tac": RULES["phien_ban"], "so_ca": len(cases), "ca": [ca(*c) for c in cases]}


if __name__ == "__main__":
    text = json.dumps(build(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        same = open(OUT, encoding="utf-8").read() == text
        print("golden.json khớp oracle hiện hành" if same else "golden.json KHÁC oracle hiện hành → chạy lại gen_golden.py")
        sys.exit(0 if same else 1)
    open(OUT, "w", encoding="utf-8").write(text)
    d = json.loads(text)
    print(f"Ghi {OUT}: {d['so_ca']} ca, quy tắc {d['phien_ban_quy_tac']}, bị chặn {sum(1 for c in d['ca'] if c['bi_chan'])}")
