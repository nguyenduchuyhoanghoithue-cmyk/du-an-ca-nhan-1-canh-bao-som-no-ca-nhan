// Nghiệm thu W05 (xuất → xóa → nhập lại giống hệt) và W06 (file sai / phiên bản lạ bị từ chối, dữ liệu cũ còn nguyên).
// Chạy: node web/test_store.mjs   (thoát mã 1 nếu trượt)
// Hợp đồng store.js: PHIEN_BAN_DU_LIEU, rong(), xuat(state, phienBanQuyTac) → chuỗi JSON,
//                    nhap(chuoi, engine, phienBanQuyTac) → {ok: true, state} | {ok: false, loi: [chuỗi]}
import { readFileSync } from "node:fs";
import { deepStrictEqual, ok, equal } from "node:assert/strict";

const doc = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), "utf8"));
const RULES = doc("../rules.json"), MSG = doc("../messages.json"), G = doc("../golden.json");
const { taoEngine } = await import("./engine.js");
const S = await import("./store.js");
const E = taoEngine(RULES, MSG), V = RULES.phien_ban;

const tuGolden = (ten) => {
  const c = G.ca.find((x) => x.ten.startsWith(ten));
  const { ho_so, nguong, khoan, the } = c.dau_vao;
  return { ho_so, nguong: nguong || {}, khoan, the };
};
const danhGia = (s) => E.danhGia(s.ho_so, s.khoan, s.the, s.nguong);

const tests = {
  "W05 xuất → nhập lại: dữ liệu và kết quả giống hệt (T01, T14, T18 gốc cuối kỳ, có ngưỡng tự đặt)"() {
    const t01 = tuGolden("T01");
    const ds = [t01, tuGolden("T14"), tuGolden("T18"), { ...tuGolden("T04"), nguong: { dsr_vang: 0.25 } },
      { ...t01, ho_so: { ...t01.ho_so, chi_thiet_yeu: 4e6, tien_du_phong: 20e6 } }];  // D16: hồ sơ có tiền dự phòng
    for (const s of ds) {
      const f = S.xuat(s, V), r = S.nhap(f, E, V);
      ok(r.ok, JSON.stringify(r.loi));
      deepStrictEqual(r.state, s);
      deepStrictEqual(danhGia(r.state), danhGia(s));
      equal(JSON.parse(f).phien_ban_du_lieu, S.PHIEN_BAN_DU_LIEU);
      equal(JSON.parse(f).phien_ban_quy_tac, V);
    }
  },
  "W05 trạng thái rỗng có cấu trúc đúng"() {
    deepStrictEqual(S.rong(), { ho_so: {}, nguong: {}, khoan: [], the: [] });
  },
  "W06 từ chối: không phải JSON, không phải object, thiếu phần"() {
    for (const f of ["{hỏng", "42", "null", "[]", JSON.stringify({ phien_ban_du_lieu: 1 })]) {
      const r = S.nhap(f, E, V);
      ok(!r.ok && r.loi.length, f);
    }
  },
  "W06 từ chối phiên bản dữ liệu lạ hoặc thiếu"() {
    const s = JSON.parse(S.xuat(tuGolden("T01"), V));
    for (const pb of [2, 0, "1", undefined]) {
      const r = S.nhap(JSON.stringify({ ...s, phien_ban_du_lieu: pb }), E, V);
      ok(!r.ok, `phiên bản ${pb}`);
    }
  },
  "W06 từ chối dữ liệu sai (T11, T17, ngưỡng ngoài khoảng, sửa ngưỡng khóa)"() {
    const s = JSON.parse(S.xuat(tuGolden("T01"), V));
    const sai = [
      { ...s, khoan: [{ ...s.khoan[0], so_ky: 6, tien_moi_ky: 100, so_tien_nhan: 1e6 }] },          // T11
      { ...s, the: [{ the_ten: "t", du_no_sao_ke: 1e6, tien_lai_sao_ke: 2e6, tra_moi_thang: 1e5, the_ngay_den_han: 5, the_tre_han: "Không" }] }, // T17
      { ...s, nguong: { dsr_vang: 0.9 } },
      { ...s, ho_so: { ...s.ho_so, tien_du_phong: -1 } },                                           // D16
      { ...s, nguong: { apr_tran_dan_su: 0.3 } },
      { ...s, khoan: "không phải danh sách" },
      { ...s, ho_so: { thu_nhap_thang: 0, ngay_nhan_luong: 10 } },
    ];
    for (const x of sai) ok(!S.nhap(JSON.stringify(x), E, V).ok, JSON.stringify(x).slice(0, 120));
  },
  "W06 nhập hỏng không đụng tới dữ liệu cũ (hàm thuần)"() {
    const cu = tuGolden("T01"), banSao = structuredClone(cu);
    S.nhap("{hỏng", E, V);
    S.nhap(JSON.stringify({ phien_ban_du_lieu: 9 }), E, V);
    deepStrictEqual(cu, banSao);
  },
  "Chỉ giữ trường theo danh mục biến (bỏ trường lạ trong file nhập)"() {
    const s = JSON.parse(S.xuat(tuGolden("T01"), V));
    s.khoan[0].la = "<script>"; s.ho_so.la = 1; s.la = 1;
    const r = S.nhap(JSON.stringify(s), E, V);
    ok(r.ok);
    ok(!("la" in r.state.khoan[0]) && !("la" in r.state.ho_so) && !("la" in r.state));
  },
};

let truot = 0;
for (const [ten, fn] of Object.entries(tests)) {
  try { fn(); console.log("ĐẠT ", ten); } catch (e) { truot++; console.log("TRƯỢT", ten, "—", e.message.split("\n")[0]); }
}
console.log(`\n${Object.keys(tests).length - truot}/${Object.keys(tests).length} đạt`);
process.exit(truot ? 1 : 0);
