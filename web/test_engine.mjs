// Nghiệm thu W01 (SPEC "Đặc tả V1"): engine.js phải khớp golden.json (đáp án oracle) 100%.
// Chạy: node web/test_engine.mjs   (thoát mã 1 nếu lệch hoặc chưa có engine)
// Hợp đồng engine: taoEngine(rules, messages) → { validate, aprKhoan, theChiSo, danhGia, loiNhan }
import { readFileSync } from "node:fs";

const doc = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), "utf8"));
const RULES = doc("../rules.json"), MSG = doc("../messages.json"), G = doc("../golden.json");
const TOL = 1e-6;

let taoEngine;
try {
  ({ taoEngine } = await import("./engine.js"));
} catch (e) {
  console.log(`TRƯỢT: chưa nạp được web/engine.js (${e.code || e.message})`);
  process.exit(1);
}
const E = taoEngine(RULES, MSG);

if (G.phien_ban_quy_tac !== RULES.phien_ban) {
  console.log(`TRƯỢT: golden.json theo quy tắc ${G.phien_ban_quy_tac}, rules.json là ${RULES.phien_ban} → chạy lại gen_golden.py`);
  process.exit(1);
}

const so = (a, b) => (typeof b === "number" && typeof a === "number" ? Math.abs(a - b) <= TOL : a === b);
const lech = [];
const ghi = (ten, truong, co, mong) => lech.push(`${ten} · ${truong}: engine ${JSON.stringify(co)}, đáp án ${JSON.stringify(mong)}`);

for (const c of G.ca) {
  const { ho_so, nguong, khoan, the } = c.dau_vao;
  const nLech = lech.length;
  try {
    const loi = E.validate(ho_so, khoan, the, nguong);
    if (c.bi_chan) {
      if (!loi.length) ghi(c.ten, "bi_chan", "không chặn", c.bi_chan);
      else if (loi[0].loai !== c.bi_chan) ghi(c.ten, "loai_chan", loi[0].loai, c.bi_chan);
      continue;
    }
    if (loi.length) { ghi(c.ten, "bi_chan", loi, null); continue; }

    c.apr_khoan.forEach((a, i) => {
      const k = khoan[i], co = E.aprKhoan(k.so_tien_nhan, k.so_ky, k.tien_moi_ky, k.kieu_tra);
      if (!so(co, a)) ghi(c.ten, `apr_khoan[${i}]`, co, a);
    });
    c.the_chi_so.forEach((t, i) => {
      const x = the[i], co = E.theChiSo(x.du_no_sao_ke, x.tien_lai_sao_ke ?? 0, x.tra_moi_thang);
      const thang = co.so_thang === Infinity ? null : co.so_thang;  // null trong golden = ∞
      if (!so(co.apr, t.apr)) ghi(c.ten, `the[${i}].apr`, co.apr, t.apr);
      if (thang !== t.so_thang) ghi(c.ten, `the[${i}].so_thang`, co.so_thang, t.so_thang);
    });

    const kq = E.danhGia(ho_so, khoan, the, nguong);
    for (const [k, v] of Object.entries(c.ket_qua)) {
      if (v !== null && typeof v === "object") {
        for (const [r, m] of Object.entries(v)) if (kq[k]?.[r] !== m) ghi(c.ten, `${k}.${r}`, kq[k]?.[r], m);
      } else if (!so(kq[k] === Infinity ? null : kq[k], v)) ghi(c.ten, k, kq[k], v);  // null trong golden = ∞ (L25)
    }
    c.loi_nhan.forEach((cau, i) => {
      const co = E.loiNhan(kq, () => i);
      for (const [r, s] of Object.entries(cau)) if (co[r] !== s) ghi(c.ten, `loi_nhan[${i}].${r}`, co[r], s);
    });
  } catch (e) {
    ghi(c.ten, "ngoại lệ", e.message, "không ném lỗi");
  }
  if (lech.length > nLech) lech.push("");
}

const caLech = new Set(lech.filter(Boolean).map((l) => l.split(" · ")[0])).size;
lech.slice(0, 60).forEach((l) => l && console.log("LỆCH", l));
console.log(`\n${G.so_ca - caLech}/${G.so_ca} ca khớp đáp án oracle (quy tắc ${RULES.phien_ban})`);
process.exit(caLech ? 1 : 0);
