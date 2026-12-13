"""Sinh golden.json: đáp án oracle cho engine V1 (D13, SPEC mục "Đặc tả V1", nghiệm thu W01–W02).
Bộ ca = cases.doi_chieu() (cùng bộ với verify_sheet.py) + T10 sau khi thêm khoản dự định.
Chạy: python gen_golden.py           → ghi golden.json
      python gen_golden.py --check   → thoát mã 1 nếu golden.json khác đáp án oracle hiện hành (W02)"""
import json, math, sys
from oracle import thu_soc, evaluate, irr_apr, kieu, the_chi_so, nguong_nguoi_dung, validate, validate_the, RULES
from loi_nhan import loi_nhan, MSG
from cases import doi_chieu, CASES, INCOME, PAYDAY, T10_NEW, THU_SOC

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
    g["ket_qua"] = kq_json(e)
    g["loi_nhan"] = [loi_nhan(e, i) for i in range(SO_CAU)]
    return g


def kq_json(e):
    return {"so_khoan_mo": e["n_open"], "M": e["M"], "dsr": e["dsr"], "apr_max": e["maxapr"], "don_han": e["bunch"],
            "so_khoan_nho": e["so_khoan_nho"], "so_thang": None if e["so_thang"] == math.inf else e["so_thang"],
            "muc": e["rules"], "muc_tong": e["overall"], "muc_goi_y": e["rules_goi_y"],
            "muc_tong_goi_y": e["overall_goi_y"], "tu_dat": e["tu_dat"]}


def soc(name, inc, pay, rows, ng, cards, m, chi, dp):
    """Ca thử sốc (D16): đầu vào như `ca` + muc_soc; hồ sơ có thêm chi_thiet_yeu, tien_du_phong khi có."""
    ho_so = {"thu_nhap_thang": inc, "ngay_nhan_luong": pay,
             **({"chi_thiet_yeu": chi} if chi is not None else {}), **({"tien_du_phong": dp} if dp is not None else {})}
    g = {"ten": name, "muc_soc": m,
         "dau_vao": {"ho_so": ho_so, "nguong": ng or {},
                     "khoan": [{k: v for k, v in zip(KHOAN, r) if k != "kieu_tra" or v is not None} for r in rows],
                     "the": [dict(zip(THE, c)) for c in cards or []]}}
    try:
        s = thu_soc(inc, pay, rows, m, ng, cards, chi, dp)
    except ValueError:
        g["bi_chan"] = True
        return g
    g["bi_chan"] = False
    g["thu_nhap_soc"], g["du_thang_dau"] = s["thu_nhap_soc"], s["du_thang_dau"]
    g["thang_tru_duoc"] = None if s["thang_tru_duoc"] == math.inf else s["thang_tru_duoc"]  # null = trụ được mãi
    g["ket_qua"] = kq_json(s["ket_qua"]) if s["ket_qua"] else None
    return g


def build_soc():
    out = [soc(n, INCOME, PAYDAY, rows, None, cards, m, chi, dp) for n, rows, cards, m, chi, dp in THU_SOC]
    # Hồi quy rộng: mọi ca đối chiếu hợp lệ × mức gợi ý; thêm biến thể chi = 50% thu nhập, dự phòng = 2 tháng thu nhập
    for c in doi_chieu():
        name, inc, pay, rows, ng, cards = c[0], c[1], c[2], c[3], c[5], c[6]
        if chan(inc, rows, ng, cards):
            continue
        for m in RULES["thu_soc"]["goi_y"]:
            out.append(soc(f"{name} | sốc {m:.0%}", inc, pay, rows, ng, cards, m, None, None))
            out.append(soc(f"{name} | sốc {m:.0%}, chi 50%, dự phòng 2 tháng", inc, pay, rows, ng, cards, m, inc / 2, 2 * inc))
    return out


def build():
    cases = [(c[0], c[1], c[2], c[3], c[5], c[6]) for c in doi_chieu()]
    cases.append(("T10 sau khi thêm khoản dự định", INCOME, PAYDAY, CASES["T01"] + [T10_NEW], None, None))
    sc = build_soc()
    return {"phien_ban_quy_tac": RULES["phien_ban"], "so_ca": len(cases), "ca": [ca(*c) for c in cases],
            "so_ca_thu_soc": len(sc), "thu_soc": sc}


if __name__ == "__main__":
    text = json.dumps(build(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        same = open(OUT, encoding="utf-8").read() == text
        print("golden.json khớp oracle hiện hành" if same else "golden.json KHÁC oracle hiện hành → chạy lại gen_golden.py")
        sys.exit(0 if same else 1)
    open(OUT, "w", encoding="utf-8").write(text)
    d = json.loads(text)
    print(f"Ghi {OUT}: {d['so_ca']} ca, quy tắc {d['phien_ban_quy_tac']}, bị chặn {sum(1 for c in d['ca'] if c['bi_chan'])}; thử sốc {d['so_ca_thu_soc']} ca")
