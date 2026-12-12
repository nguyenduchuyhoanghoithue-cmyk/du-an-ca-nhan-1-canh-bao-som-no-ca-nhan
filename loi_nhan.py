"""Câu nhắn theo quy tắc × mức (P11, D09). Oracle cho cột "Lời nhắn" của sheet; V1 dùng lại, chọn câu ngẫu nhiên.
Chỉ dùng chung messages.json với sheet; phần điền chỗ trống viết riêng."""
import json, math, os

MSG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "messages.json"), encoding="utf-8"))


def pct(x):
    """Phần trăm số nguyên, làm tròn nửa lên như TEXT(x,"0%") của Sheets/LibreOffice."""
    return f"{math.floor(x * 100 + 0.5)}%"


def render(rule, level, ctx, i=0):
    """Câu thứ i của ô (rule, level), điền chỗ trống từ ctx; Đỏ nối dòng trợ giúp. Không có câu → ""."""
    cs = MSG["cau"].get(rule, {}).get(level)
    if not cs:
        return ""
    vals = {"dsr": pct(ctx.get("dsr", 0)), "apr": pct(ctx.get("apr", 0)),
            "don_han": pct(ctx.get("don_han", 0)), "so_khoan_nho": str(ctx.get("so_khoan_nho", 0)), "so_thang": str(ctx.get("so_thang", 0))}
    out = cs[i % len(cs)]
    for k in MSG["cho_trong"][rule]:
        out = out.replace("{" + k + "}", vals[k])
    return f'{out} {MSG["tro_giup"]}' if level == "Đỏ" else out


def loi_nhan(result, i=0):
    """Câu nhắn cho từng quy tắc theo mức của người dùng, từ kết quả oracle.evaluate."""
    ctx = {"dsr": result["dsr"], "apr": result["maxapr"], "don_han": result["bunch"], "so_khoan_nho": result["so_khoan_nho"],
           "so_thang": result["so_thang"]}
    return {r: render(r, lv, ctx, i) for r, lv in result["rules"].items()}
