"""Kiểm thử câu nhắn P11 / D09 (SPEC.md, mục "Câu nhắn theo mức").
Chạy: python test_loi_nhan.py   (thoát mã 1 nếu trượt)"""
import re
from cases import CASES, CARDS, INCOME, PAYDAY
from oracle import evaluate
from loi_nhan import MSG, render, loi_nhan, pct

# Ô quy tắc × mức có thể xảy ra — viết tay theo SPEC, độc lập với messages.json
REACHABLE = {"R01": {"Vàng", "Cam", "Đỏ"}, "R02": {"Vàng", "Cam"}, "R03": {"Vàng", "Cam", "Đỏ"},
             "R04": {"Vàng", "Đỏ"}, "R05": {"Vàng", "Cam"}, "R07": {"Đỏ"}, "R08": {"Đỏ"}, "R09": {"Vàng", "Đỏ"}}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⏠-⏿]")
ALL = [(r, m, c) for r, lv in MSG["cau"].items() for m, cs in lv.items() for c in cs]


def test_du_o_va_moi_o_it_nhat_3_cau():
    assert {r: set(v) for r, v in MSG["cau"].items()} == REACHABLE
    assert all(len(cs) >= 3 for lv in MSG["cau"].values() for cs in lv.values())


def test_khong_trung_cau():
    texts = [c for _, _, c in ALL]
    assert len(texts) == len(set(texts))


def test_cho_trong_hop_le_theo_quy_tac():
    for r, _, c in ALL:
        assert set(re.findall(r"\{(\w+)\}", c)) <= set(MSG["cho_trong"][r]), (r, c)


def test_tu_cam_khop_nguyen_tu():
    for word in MSG["tu_cam"]:
        pat = re.compile(rf"(?<!\w){re.escape(word)}(?!\w)", re.IGNORECASE)
        for r, m, c in ALL:
            assert not pat.search(c), (word, r, m, c)
    assert not re.search(r"(?<!\w)ngu(?!\w)", "nguồn")  # "nguồn" không bị bắt nhầm


def test_do_nghiem_tuc_khong_emoji():
    for r, m, c in ALL:
        if m == "Đỏ":
            assert not EMOJI.search(c), (r, c)


def test_do_luon_kem_tro_giup():
    for r, lv in MSG["cau"].items():
        if "Đỏ" in lv:
            for i in range(len(lv["Đỏ"])):
                out = render(r, "Đỏ", {"dsr": .6, "apr": 1.2}, i)
                assert out.endswith(MSG["tro_giup"]) and "113" in out
    assert MSG["tro_giup"] not in render("R01", "Cam", {"dsr": .45})


def test_xanh_tat_khong_nhac():
    assert render("R01", "Xanh", {"dsr": .1}) == "" and render("R06", "Tắt", {}) == ""


def test_lam_tron_phan_tram_nua_len():
    assert pct(1 / 3) == "33%" and pct(0.125) == "13%" and pct(0.3349) == "33%" and pct(0.3) == "30%" and pct(0) == "0%"


def test_T01_dien_so_that():
    out = loi_nhan(evaluate(INCOME, PAYDAY, CASES["T01"]))
    assert out["R01"] == "Tháng này bạn dành 33% thu nhập để trả nợ rồi đó. Chậm lại xíu nha 🐢"
    assert out["R03"] == "" and "{" not in "".join(out.values())


def test_T04_cam_lai_39():
    out = loi_nhan(evaluate(INCOME, PAYDAY, CASES["T04"]))
    assert out["R03"].startswith("Ối dồi ôi, có khoản lãi thật tới 39%/năm!")


def test_T07_T08_T09_cho_trong_khac():
    assert "5 khoản" in loi_nhan(evaluate(INCOME, PAYDAY, CASES["T07"]))["R02"]
    assert "16% thu nhập" in loi_nhan(evaluate(INCOME, PAYDAY, CASES["T08"]))["R05"]
    assert loi_nhan(evaluate(INCOME, PAYDAY, CASES["T09"]))["R07"].endswith(MSG["tro_giup"])


def test_theo_nguong_nguoi_dung():
    r = evaluate(INCOME, PAYDAY, CASES["T01"], {"dsr_vang": 0.35})
    assert loi_nhan(r)["R01"] == ""  # theo ngưỡng của bạn: Xanh → không nhắc



def test_R09_dien_so_thang():  # D12
    e = evaluate(INCOME, PAYDAY, [], None, CARDS["T14"])
    assert "29 tháng" in loi_nhan(e)["R09"]
    e = evaluate(INCOME, PAYDAY, [], None, CARDS["T15"])
    assert loi_nhan(e)["R09"].endswith(MSG["tro_giup"])



def test_L26_lam_tron_nua_len_ca_that():  # DSR 37,5% → "38%" (nửa lên), không phải "37%"
    from cases import BIEN
    inc, rows, cards, ng = BIEN["L26 làm tròn DSR 37,5%"]
    assert "38%" in loi_nhan(evaluate(inc, PAYDAY, rows, ng, cards))["R01"]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    tests = [(k, v) for k, v in dict(globals()).items() if k.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn(); print("ĐẠT ", name)
        except Exception as e:
            failed += 1; print("TRƯỢT", name, repr(e))
    print(f"\n{len(tests) - failed}/{len(tests)} đạt")
    sys.exit(1 if failed else 0)
