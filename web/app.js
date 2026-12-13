// Giao diện V1 (SPEC "Đặc tả V1" — 6 màn hình). Mọi phép tính qua engine.js; lưu/xuất/nhập qua store.js.
// Không mạng ra ngoài: chỉ tải rules.json, messages.json của chính repo.
import { taoEngine } from "./engine.js";
import * as S from "./store.js";

const PHIEN_BAN_APP = "1.0.0";
const $man = document.getElementById("man");
let R, M, E, st, tab = "tong_quan";
let ui = {};          // trạng thái tạm của màn (form đang sửa, xác nhận xóa, kết quả thử mua) — không lưu
let nhanCache = { khoa: "", gt: null };

// ---------- định dạng kiểu Việt Nam ----------
const nf = (d) => new Intl.NumberFormat("vi-VN", { maximumFractionDigits: d });
const tien = (x) => (Math.abs(x) >= 1e6 ? `${nf(2).format(x / 1e6)} triệu` : `${nf(0).format(x)} đ`);
const pt = (x) => `${nf(1).format(x * 100)}%`;
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const badge = (m) => (m === "Tắt" ? `<span class="muc mtat">Chưa áp dụng</span>` : `<span class="muc m${R.muc.indexOf(m)}">${esc(m)}</span>`);

// Nhãn + căn cứ ngưỡng (chữ hiển thị; giá trị ngưỡng luôn đọc từ rules.json). Nguồn: SPEC bảng "Căn cứ ngưỡng".
const NHAN = {
  dsr_vang: ["Tỷ lệ trả nợ/thu nhập — Vàng", "pct", "Chuẩn tham chiếu (yếu)"],
  dsr_cam: ["Tỷ lệ trả nợ/thu nhập — Cam", "pct", "Phán đoán (D08)"],
  dsr_do: ["Tỷ lệ trả nợ/thu nhập — Đỏ", "pct", "Chuẩn tham chiếu: trần DSTI 50% (ECB 2025)"],
  apr_vang: ["Lãi suất thật/năm — Vàng", "pct", "Chuẩn tham chiếu: mượn mốc trần dân sự 20%"],
  apr_cam: ["Lãi suất thật/năm — Cam", "pct", "Phán đoán (D08)"],
  apr_do: ["Lãi suất thật/năm — Đỏ", "pct", "Phán đoán, chưa có nguồn"],
  apr_tran_dan_su: ["Trần lãi dân sự (bên không phải TCTD)", "pct", "Luật: Điều 468 BLDS 2015 — khóa"],
  apr_do_ngoai_tctd: ["Lãi bên không phải TCTD — Đỏ", "pct", "Luật: gấp 5 lần trần, Điều 201 BLHS — khóa"],
  don_han_vang: ["Dồn hạn trước ngày lương — Vàng", "pct", "Phán đoán, chưa có nguồn"],
  don_han_cam: ["Dồn hạn trước ngày lương — Cam", "pct", "Phán đoán (D08)"],
  don_han_so_ngay: ["Số ngày tính dồn hạn trước lương", "ngay", "Phán đoán, chưa có nguồn"],
  khoan_nho_tien_ky: ["Khoản nhỏ = tiền mỗi kỳ dưới", "vnd", "Phán đoán, cần dữ liệu BNPL thật"],
  khoan_nho_so_khoan: ["Số khoản nhỏ để cảnh báo", "so", "Phán đoán, chưa có nguồn"],
  the_so_thang_vang: ["Thẻ: số tháng trả hết tối đa trước khi báo Vàng", "thang", "Phán đoán (D12)"],
};
const hienNguong = (k, v) => ({ pct: pt(v), vnd: tien(v), ngay: `${v} ngày`, so: `${v} khoản`, thang: `${v} tháng` }[NHAN[k][1]]);
const vaoO = (k, v) => (NHAN[k][1] === "pct" ? +(v * 100).toFixed(4) : v);   // giá trị hiển thị trong ô
const tuO = (k, v) => (NHAN[k][1] === "pct" ? v / 100 : v);

// ---------- lưu trữ ----------
function luu() { localStorage.setItem(S.KHOA, S.xuat(st, R.phien_ban)); }
function napLuu() {
  const tho = localStorage.getItem(S.KHOA);
  if (!tho) return S.rong();
  const r = S.nhap(tho, E, R.phien_ban);
  if (r.ok) return r.state;
  // Không ghi đè dữ liệu hỏng: cất sang khóa khác để còn cứu được.
  localStorage.setItem(`${S.KHOA}_hong_${Date.now()}`, tho);
  ui.canhBaoNap = r.loi;
  return S.rong();
}

// ---------- tính toán dùng chung ----------
const coHoSo = () => st.ho_so.thu_nhap_thang > 0 && st.ho_so.ngay_nhan_luong >= 1;
const HO_SO_GIA = { thu_nhap_thang: 1, ngay_nhan_luong: 1 };   // để kiểm riêng một khoản/thẻ/ngưỡng
function tinh(khoan = st.khoan) {
  const loi = E.validate(st.ho_so, khoan, st.the, st.nguong);
  return loi.length ? { loi } : { kq: E.danhGia(st.ho_so, khoan, st.the, st.nguong) };
}
function loiNhan(kq) {   // ngẫu nhiên nhưng giữ nguyên câu khi dữ liệu không đổi
  const khoa = JSON.stringify(kq);
  if (nhanCache.khoa !== khoa) nhanCache = { khoa, gt: E.loiNhan(kq) };
  return nhanCache.gt;
}
// Thông báo của engine dùng tên biến; đổi sang chữ người dùng đọc được.
function dichLoi(s) {
  s = s.replace(/Ngưỡng (\w+) ngoài khoảng ([\d.]+)–([\d.]+)/, (_, k, a, b) =>
    NHAN[k] ? `${NHAN[k][0]}: phải trong khoảng ${hienNguong(k, +a)}–${hienNguong(k, +b)}` : _);
  for (const k of Object.keys(NHAN).sort((x, y) => y.length - x.length)) s = s.replaceAll(k, NHAN[k][0]);  // khóa dài trước: apr_do_ngoai_tctd ⊃ apr_do
  return s;
}
const hopLoi = (loi, tieuDe = "Chưa tính được vì dữ liệu có lỗi:", boTienTo = false) =>
  `<div class="khoi loi" role="alert"><b>${esc(tieuDe)}</b><ul>${loi.map((l) => {
    const s = dichLoi(l.thong_bao ?? l);
    return `<li>${esc(boTienTo ? s.replace(/^(Khoản|Thẻ) 1: /, "") : s)}</li>`;
  }).join("")}</ul></div>`;

// ---------- form dùng chung ----------
// Nhãn gắn với ô bằng for/id, gợi ý gắn bằng aria-describedby (trình đọc màn hình đọc được).
const o = (nhan, trong, goiY = "") => {
  const id = `i-${/name="(\w+)"/.exec(trong)[1]}`;
  const o2 = trong.replace(/^<(\w+) /, `<$1 id="${id}"${goiY ? ` aria-describedby="${id}-g"` : ""} `);
  return `<div class="o"><label for="${id}">${nhan}</label>${o2}${goiY ? `<small id="${id}-g">${goiY}</small>` : ""}</div>`;
};
const oSo = (ten, gt, thuocTinh = "") => `<input name="${ten}" type="number" inputmode="decimal" step="any" value="${gt ?? ""}" ${thuocTinh}>`;
const oChu = (ten, gt) => `<input name="${ten}" type="text" maxlength="60" value="${esc(gt)}">`;
const oChon = (ten, ds, gt) => `<select name="${ten}">${ds.map((x) => `<option${x === gt ? " selected" : ""}>${esc(x)}</option>`).join("")}</select>`;
const docSo = (fd, k) => (fd.get(k) === "" || fd.get(k) == null ? undefined : Number(fd.get(k)));

function formKhoan(k = {}, id = "f-khoan", nutLuu = "Lưu khoản") {
  const DM = R.danh_muc;
  return `<form id="${id}" class="khoi" novalidate><div class="luoi">
    ${o("Loại", oChon("loai", DM.loai, k.loai))}
    ${o("Bên cho vay", oChon("ben_cho_vay", DM.ben_cho_vay, k.ben_cho_vay))}
    ${o("Tên gợi nhớ", oChu("ten", k.ten))}
    ${o("Số tiền thực nhận (đ)", oSo("so_tien_nhan", k.so_tien_nhan, 'min="1"'), "Số tiền thật sự về tay, đã trừ phí (D10). Trả góp 0% có phí: nhập giá đã trừ phí.")}
    ${o("Số kỳ (tháng)", oSo("so_ky", k.so_ky, 'min="1" max="120" step="1"'))}
    ${o("Cách trả", oChon("kieu_tra", DM.kieu_tra, k.kieu_tra), "Vay mà mỗi tháng chỉ trả tiền lãi, cuối kỳ trả lại nguyên gốc: chọn \"" + DM.kieu_tra[1] + "\".")}
    ${o("Tiền mỗi kỳ (đ)", oSo("tien_moi_ky", k.tien_moi_ky, 'min="1"'), "Trả đều: gồm cả gốc lẫn lãi. Trả lãi, gốc cuối kỳ: chỉ nhập tiền lãi mỗi tháng.")}
    ${o("Ngày đến hạn (1–31)", oSo("ngay_den_han", k.ngay_den_han, 'min="1" max="31" step="1"'))}
    ${o("Mục đích", oChon("muc_dich", DM.muc_dich, k.muc_dich))}
    ${o("Số kỳ đã trả", oSo("ky_da_tra", k.ky_da_tra ?? 0, 'min="0" step="1"'), "Kỳ đang trễ chưa trả thì không tính (D11).")}
    ${o("Đang trễ hạn", oChon("dang_tre_han", DM.dang_tre_han, k.dang_tre_han))}
  </div><div class="nut"><button class="b chinh" type="submit">${nutLuu}</button><button class="b" type="button" data-act="huy">Hủy</button></div>
  ${ui.loiForm ? hopLoi(ui.loiForm, "Chưa lưu được:", true) : ""}</form>`;
}
function docKhoan(form) {
  const fd = new FormData(form);
  return { loai: fd.get("loai"), ben_cho_vay: fd.get("ben_cho_vay"), ten: fd.get("ten").trim(),
    so_tien_nhan: docSo(fd, "so_tien_nhan"), so_ky: docSo(fd, "so_ky"), tien_moi_ky: docSo(fd, "tien_moi_ky"),
    ngay_den_han: docSo(fd, "ngay_den_han"), muc_dich: fd.get("muc_dich"), ky_da_tra: docSo(fd, "ky_da_tra") ?? 0,
    dang_tre_han: fd.get("dang_tre_han"), kieu_tra: fd.get("kieu_tra") };
}

function formThe(t = {}) {
  return `<form id="f-the" class="khoi" novalidate><div class="luoi">
    ${o("Tên thẻ", oChu("the_ten", t.the_ten))}
    ${o("Dư nợ sao kê (đ)", oSo("du_no_sao_ke", t.du_no_sao_ke, 'min="1"'))}
    ${o("Tiền lãi trên sao kê (đ)", oSo("tien_lai_sao_ke", t.tien_lai_sao_ke ?? 0, 'min="0"'), "Dòng \"lãi\" trên sao kê gần nhất; chưa phát sinh lãi thì để 0.")}
    ${o("Trả mỗi tháng (đ)", oSo("tra_moi_thang", t.tra_moi_thang, 'min="1"'))}
    ${o("Ngày đến hạn (1–31)", oSo("the_ngay_den_han", t.the_ngay_den_han, 'min="1" max="31" step="1"'))}
    ${o("Đang trễ hạn", oChon("the_tre_han", R.danh_muc.dang_tre_han, t.the_tre_han))}
  </div><div class="nut"><button class="b chinh" type="submit">Lưu thẻ</button><button class="b" type="button" data-act="huy">Hủy</button></div>
  ${ui.loiForm ? hopLoi(ui.loiForm, "Chưa lưu được:", true) : ""}</form>`;
}
function docThe(form) {
  const fd = new FormData(form);
  return { the_ten: fd.get("the_ten").trim(), du_no_sao_ke: docSo(fd, "du_no_sao_ke"), tien_lai_sao_ke: docSo(fd, "tien_lai_sao_ke") ?? 0,
    tra_moi_thang: docSo(fd, "tra_moi_thang"), the_ngay_den_han: docSo(fd, "the_ngay_den_han"), the_tre_han: fd.get("the_tre_han") };
}

// ---------- 1. Tổng quan ----------
function manTongQuan() {
  if (!coHoSo()) return `<h2>Tổng quan</h2><div class="khoi canh"><p>Nhập thu nhập và ngày nhận lương ở màn <b>Hồ sơ</b> trước.</p>
    <div class="nut"><button class="b chinh" data-tab="ho_so">Mở Hồ sơ</button></div></div>`;
  const { loi, kq } = tinh();
  if (loi) return `<h2>Tổng quan</h2>${hopLoi(loi)}`;
  const nhan = loiNhan(kq);
  const dong = Object.entries(R.quy_tac).map(([r, q]) => {
    const m = kq.muc[r] ?? "Tắt", g = kq.muc_goi_y[r] ?? "Tắt";
    return `<tr><td><b>${r}</b> ${esc(q.ten)}${q.ap_dung ? "" : `<br><small>${esc(q.ly_do || "")}</small>`}</td>
      <td data-nhan="Của bạn">${badge(m)}</td><td data-nhan="Gợi ý">${badge(g)}</td><td class="loi-nhan">${esc(nhan[r] || "")}</td></tr>`;
  }).join("");
  return `<h2>Tổng quan</h2>
  <div class="khoi tong"><p class="phu">Mức cảnh báo chung</p><p class="lon">${badge(kq.muc_tong)}</p>
    ${kq.tu_dat ? `<p><small>Đang dùng ngưỡng tự đặt · theo ngưỡng gợi ý: ${badge(kq.muc_tong_goi_y)}</small></p>` : `<p><small>Theo ngưỡng gợi ý</small></p>`}
    <p><small>Quy tắc ${esc(R.phien_ban)} · mức chung là mức nặng nhất trong các quy tắc</small></p></div>
  ${kq.muc_tong === R.muc[3] ? `<div class="khoi tro-giup" role="note"><b>Cần hỗ trợ ngay?</b><p>${esc(M.tro_giup)}</p></div>` : ""}
  <div class="khoi chiso">
    <div>Trả nợ mỗi tháng<b>${tien(kq.M)}</b></div>
    <div>Trả nợ / thu nhập<b>${pt(kq.dsr)}</b></div>
    <div>Lãi thật cao nhất<b>${pt(kq.apr_max)}/năm</b></div>
    <div>Dồn trước ngày lương<b>${pt(kq.don_han)}</b></div>
    <div>Khoản đang mở<b>${kq.so_khoan_mo}</b></div>
  </div>
  <div class="khoi"><table class="qt"><thead><tr><th>Quy tắc</th><th>Ngưỡng của bạn</th><th>Ngưỡng gợi ý</th><th>Lời nhắn</th></tr></thead><tbody>${dong}</tbody></table></div>`;
}

// ---------- 2. Khoản nợ ----------
function manKhoan() {
  if (ui.sua != null && ui.loai === "khoan") return `<h2>${ui.sua === -1 ? "Thêm khoản" : "Sửa khoản"}</h2>${formKhoan(ui.nhap ?? (ui.sua === -1 ? {} : st.khoan[ui.sua]))}`;
  const ds = st.khoan.map((k, i) => {
    let apr = "";
    const goc = R.nhom.goc_cuoi_ky.includes(k.kieu_tra);  // D15: chi phí vay = n × lãi; gốc trả riêng kỳ cuối
    try { apr = `Lãi thật ${pt(E.aprKhoan(k.so_tien_nhan, k.so_ky, k.tien_moi_ky, k.kieu_tra))}/năm · chi phí vay ${tien(k.so_ky * k.tien_moi_ky - (goc ? 0 : k.so_tien_nhan))}`; } catch { /* dữ liệu sai: Tổng quan báo lỗi */ }
    const xong = (k.ky_da_tra ?? 0) >= k.so_ky, tre = R.nhom.tre_han.includes(k.dang_tre_han);
    return `<div class="khoi"><div class="dong"><h3>${esc(k.ten || k.loai)}</h3><span>${tien(k.tien_moi_ky)}/kỳ${goc ? ` + gốc ${tien(k.so_tien_nhan)} kỳ cuối` : ""}</span></div>
      <p class="phu">${esc(k.loai)} · ${esc(k.ben_cho_vay)} · ${esc(k.muc_dich)} · đến hạn ngày ${k.ngay_den_han}</p>
      <p>Đã trả ${k.ky_da_tra ?? 0}/${k.so_ky} kỳ${xong ? " — đã xong" : ""}${apr ? ` · ${apr}` : ""}</p>
      <div class="nut">
        <button class="b" data-act="tra-ky" data-i="${i}" ${xong ? "disabled" : ""}>Đã trả thêm 1 kỳ</button>
        <button class="b" data-act="tre" data-i="${i}" aria-pressed="${tre}">Đang trễ hạn: ${tre ? "Có" : "Không"}</button>
        <button class="b" data-act="sua" data-loai="khoan" data-i="${i}">Sửa</button>
        ${ui.xoa === `khoan${i}` ? `<button class="b nguy chinh" data-act="xoa-that" data-loai="khoan" data-i="${i}">Bấm lần nữa để xóa</button>`
          : `<button class="b nguy" data-act="xoa" data-loai="khoan" data-i="${i}">Xóa</button>`}
      </div></div>`;
  }).join("");
  return `<div class="dong"><h2>Khoản nợ (${st.khoan.length})</h2><button class="b chinh" data-act="them" data-loai="khoan">+ Thêm khoản</button></div>
    ${ds || `<p class="phu">Chưa có khoản nào. Thẻ tín dụng nhập ở màn <b>Thẻ</b>.</p>`}`;
}

// ---------- 3. Thẻ tín dụng ----------
function manThe() {
  if (ui.sua != null && ui.loai === "the") return `<h2>${ui.sua === -1 ? "Thêm thẻ" : "Sửa thẻ"}</h2>${formThe(ui.nhap ?? (ui.sua === -1 ? {} : st.the[ui.sua]))}`;
  const ds = st.the.map((t, i) => {
    const c = E.theChiSo(t.du_no_sao_ke, t.tien_lai_sao_ke ?? 0, t.tra_moi_thang);
    const tre = R.nhom.tre_han.includes(t.the_tre_han);
    return `<div class="khoi"><div class="dong"><h3>${esc(t.the_ten || "Thẻ")}</h3><span>trả ${tien(t.tra_moi_thang)}/tháng</span></div>
      <p class="phu">Dư nợ ${tien(t.du_no_sao_ke)} · lãi sao kê ${tien(t.tien_lai_sao_ke ?? 0)} · đến hạn ngày ${t.the_ngay_den_han}</p>
      <p>Lãi thật ${pt(c.apr)}/năm · ${c.so_thang === Infinity ? "<b>Không trả hết</b> (trả không vượt tiền lãi)" : `trả hết sau khoảng ${c.so_thang} tháng`}</p>
      <div class="nut">
        <button class="b" data-act="tre-the" data-i="${i}" aria-pressed="${tre}">Đang trễ hạn: ${tre ? "Có" : "Không"}</button>
        <button class="b" data-act="sua" data-loai="the" data-i="${i}">Sửa</button>
        ${ui.xoa === `the${i}` ? `<button class="b nguy chinh" data-act="xoa-that" data-loai="the" data-i="${i}">Bấm lần nữa để xóa</button>`
          : `<button class="b nguy" data-act="xoa" data-loai="the" data-i="${i}">Xóa</button>`}
      </div></div>`;
  }).join("");
  return `<div class="dong"><h2>Thẻ tín dụng (${st.the.length})</h2><button class="b chinh" data-act="them" data-loai="the">+ Thêm thẻ</button></div>
    ${ds || `<p class="phu">Chưa có thẻ nào.</p>`}<p><small>Giản lược: coi tiền lãi sao kê gần nhất là cố định mỗi tháng.</small></p>`;
}

// ---------- 4. Hồ sơ và ngưỡng ----------
function manHoSo() {
  const h = ui.nhapHoSo ?? st.ho_so, N = { ...R.nguong, ...(ui.nhapNguong ?? st.nguong) };
  const ngu = Object.keys(R.nguong).map((k) => {
    const khoa = R.khoa.includes(k), [a, b] = R.khoang[k] || [R.nguong[k], R.nguong[k]];
    const buoc = R.so_nguyen.includes(k) ? "1" : NHAN[k][1] === "pct" ? "0.1" : "any";
    return `<div class="ngu${khoa ? " khoa" : ""}"><label class="ten" for="n-${k}">${NHAN[k][0]}${NHAN[k][1] === "pct" ? " (%)" : ""}</label>
      <input id="n-${k}" name="${k}" type="number" inputmode="decimal" step="${buoc}" min="${vaoO(k, a)}" max="${vaoO(k, b)}" value="${vaoO(k, N[k])}" ${khoa ? "disabled" : ""}>
      <small>Gợi ý ${hienNguong(k, R.nguong[k])}${khoa ? "" : ` · cho phép ${hienNguong(k, a)}–${hienNguong(k, b)}`} · ${NHAN[k][2]}</small></div>`;
  }).join("");
  return `<h2>Hồ sơ</h2>
  <form id="f-ho-so" class="khoi" novalidate><div class="luoi">
    ${o("Thu nhập mỗi tháng (đ)", oSo("thu_nhap_thang", h.thu_nhap_thang, 'min="1"'), "Tiền về tay mỗi tháng.")}
    ${o("Ngày nhận lương (1–31)", oSo("ngay_nhan_luong", h.ngay_nhan_luong, 'min="1" max="31" step="1"'))}
    ${o("Chi thiết yếu mỗi tháng (đ, không bắt buộc)", oSo("chi_thiet_yeu", h.chi_thiet_yeu, 'min="0"'), "Nhà, ăn, đi lại. Dùng khi thử sốc thu nhập.")}
    ${o("Tiền dự phòng hiện có (đ, không bắt buộc)", oSo("tien_du_phong", h.tien_du_phong, 'min="0"'), "Tiền tiết kiệm dùng được khi thu nhập giảm. Dùng khi thử sốc thu nhập.")}
  </div><div class="nut"><button class="b chinh" type="submit">Lưu hồ sơ</button></div>
  ${ui.loiHoSo ? hopLoi(ui.loiHoSo, "Chưa lưu được:") : ui.daLuu === "ho_so" ? `<div class="khoi ok" role="status">Đã lưu hồ sơ.</div>` : ""}</form>
  <h2>Ngưỡng cảnh báo</h2>
  <form id="f-nguong" class="khoi" novalidate>
    <p><small>Ngưỡng là gợi ý; bạn chỉnh được trong khoảng cho phép. Ngưỡng theo luật (🔒) không sửa được. Tổng quan luôn hiện thêm mức theo ngưỡng gợi ý để so.</small></p>
    ${ngu}
    <div class="nut"><button class="b chinh" type="submit">Lưu ngưỡng</button><button class="b" type="button" data-act="ve-goi-y">Về gợi ý</button></div>
    ${ui.loiNguong ? hopLoi(ui.loiNguong, "Chưa lưu được:") : ui.daLuu === "nguong" ? `<div class="khoi ok" role="status">Đã lưu ngưỡng.</div>` : ""}
  </form>`;
}

// ---------- 5. Kiểm tra trước khi mua (T10) ----------
function manThuMua() {
  const dau = `<h2>Kiểm tra trước khi mua</h2><p class="phu">Nhập khoản bạn định vay/mua trả góp để xem mức cảnh báo thay đổi thế nào. Không lưu gì.</p>`;
  if (!coHoSo()) return `${dau}<div class="khoi canh"><p>Nhập hồ sơ trước.</p></div>`;
  const truoc = tinh();
  if (truoc.loi) return `${dau}${hopLoi(truoc.loi, "Dữ liệu hiện tại có lỗi, sửa trước đã:")}`;
  let kq = "";
  if (ui.thuMua) {
    const sau = tinh([...st.khoan, ui.thuMua]);
    kq = sau.loi ? hopLoi(sau.loi, "Khoản dự định chưa hợp lệ:")
      : `<div class="khoi" role="status"><h3>Nếu thêm khoản này</h3>
        <p class="truoc-sau">Trả nợ / thu nhập: <b>${pt(truoc.kq.dsr)}</b> → <b>${pt(sau.kq.dsr)}</b></p>
        <p class="truoc-sau">Mức chung: ${badge(truoc.kq.muc_tong)} → ${badge(sau.kq.muc_tong)}</p>
        <p>Lãi thật khoản này: ${pt(E.aprKhoan(ui.thuMua.so_tien_nhan, ui.thuMua.so_ky, ui.thuMua.tien_moi_ky, ui.thuMua.kieu_tra))}/năm</p>
        ${Object.keys(sau.kq.muc).filter((r) => sau.kq.muc[r] !== truoc.kq.muc[r])
          .map((r) => `<p>${r} ${esc(R.quy_tac[r].ten)}: ${badge(truoc.kq.muc[r])} → ${badge(sau.kq.muc[r])}</p>`).join("")}
        <div class="nut"><button class="b" data-act="dong-thu">Đóng (không lưu)</button></div></div>`;
  }
  return `${dau}${formKhoan(ui.thuMuaNhap || {}, "f-thu-mua", "Kiểm tra")}${kq}${khoiSoc(truoc.kq)}`;
}

// Thử sốc thu nhập (D16, SPEC công thức 9): xem thử, không lưu mức sốc, không đổi mức chung.
function khoiSoc(truoc) {
  const TS = R.thu_soc, m = ui.mucSoc;
  const nguon = (x) => Object.entries(TS.nguon).find(([k]) => +k === x)?.[1] ?? "Mức bạn tự chọn";
  const nut = TS.goi_y.map((x) => `<button class="b${x === m ? " chinh" : ""}" type="button" data-act="soc" data-m="${x}">Giảm ${pt(x).replace(",0", "")}</button>`).join("");
  let kq = "";
  if (m != null) {
    const r = E.thuSoc(st.ho_so, st.khoan, st.the, st.nguong, m);
    if (r.loi) kq = hopLoi(r.loi, "Chưa thử được:");
    else {
      const h = st.ho_so, thieu = [h.chi_thiet_yeu == null && "chi thiết yếu (đang tính là 0, kết quả lạc quan)", h.tien_du_phong == null && "tiền dự phòng (đang tính là 0)"].filter(Boolean);
      const tru = r.thang_tru_duoc === Infinity ? "Tiền dự phòng không cạn: đủ trả nợ và chi thiết yếu mọi tháng"
        : r.thang_tru_duoc === 0 ? "Không đủ ngay từ tháng đầu" : `Trụ được <b>${r.thang_tru_duoc} tháng</b>, sau đó thiếu tiền`;
      kq = `<div class="khoi" role="status"><h3>Nếu thu nhập giảm ${pt(m)}</h3>
        <p><small>${esc(nguon(m))}</small></p>
        <p>Thu nhập còn: <b>${tien(r.thu_nhap_soc)}</b>/tháng</p>
        ${r.ket_qua ? `<p class="truoc-sau">Trả nợ / thu nhập: <b>${pt(truoc.dsr)}</b> → <b>${pt(r.ket_qua.dsr)}</b></p>
          <p class="truoc-sau">Mức chung: ${badge(truoc.muc_tong)} → ${badge(r.ket_qua.muc_tong)}</p>
          ${Object.keys(r.ket_qua.muc).filter((q) => r.ket_qua.muc[q] !== truoc.muc[q])
            .map((q) => `<p>${q} ${esc(R.quy_tac[q].ten)}: ${badge(truoc.muc[q])} → ${badge(r.ket_qua.muc[q])}</p>`).join("")}`
          : `<p>Không còn thu nhập nên không tính mức cảnh báo; xem số tháng trụ được.</p>`}
        <p>Tháng đầu ${r.du_thang_dau >= 0 ? `dư <b>${tien(r.du_thang_dau)}</b>` : `thiếu <b>${tien(-r.du_thang_dau)}</b>`} sau khi trả nợ và chi thiết yếu.</p>
        <p class="truoc-sau">${tru}.</p>
        ${thieu.length ? `<p><small>Chưa nhập ${thieu.join(", ")} ở màn Hồ sơ.</small></p>` : ""}
        <p><small>Giả định: trả đúng lịch các khoản hiện có, không vay thêm. Mức cảnh báo đã lưu không đổi.</small></p></div>`;
    }
  }
  return `<h2>Thử sốc thu nhập</h2><p class="phu">Nếu thu nhập giảm thì mức cảnh báo thành gì, tiền dự phòng trụ được bao lâu. Không lưu gì.</p>
  <form id="f-thu-soc" class="khoi" novalidate><div class="nut">${nut}</div>
    <div class="luoi">${o("Hoặc tự nhập mức giảm (%)", oSo("muc_soc", m != null ? +(m * 100).toFixed(4) : "", `min="${TS.khoang[0] * 100}" max="${TS.khoang[1] * 100}" step="any"`), `Từ ${pt(TS.khoang[0])} đến ${pt(TS.khoang[1])}.`)}</div>
    <div class="nut"><button class="b chinh" type="submit">Thử</button></div></form>${kq}`;
}

// ---------- 6. Dữ liệu ----------
function manDuLieu() {
  return `<h2>Dữ liệu của bạn</h2>
  <div class="khoi"><p>Dữ liệu chỉ nằm trong trình duyệt trên máy này. App không gửi dữ liệu đi đâu, không dùng cookie, không đo lượt dùng.</p>
    <div class="nut">
      <button class="b chinh" data-act="xuat">Xuất file JSON</button>
      <label class="b" for="nhap-file" tabindex="0">Nhập file JSON…</label>
      <input id="nhap-file" type="file" accept=".json,application/json" hidden>
    </div>
    ${ui.thongBaoNhap ? (ui.thongBaoNhap.ok ? `<div class="khoi ok" role="status">${esc(ui.thongBaoNhap.ok)}</div>` : hopLoi(ui.thongBaoNhap.loi, "Không nhập file — dữ liệu cũ giữ nguyên:")) : ""}
  </div>
  <div class="khoi"><h3>Xóa hết dữ liệu</h3>
    ${ui.xacNhanXoaHet ? `<p><b>Xóa toàn bộ hồ sơ, ngưỡng, khoản nợ và thẻ trên máy này? Không hoàn tác được.</b> Nên xuất file trước.</p>
      <div class="nut"><button class="b nguy chinh" data-act="xoa-het-that">Xóa hết</button><button class="b" data-act="huy-xoa-het">Hủy</button></div>`
      : `<div class="nut"><button class="b nguy" data-act="xoa-het">Xóa hết dữ liệu…</button></div>`}
  </div>
  <div class="khoi"><p><small>App ${PHIEN_BAN_APP} · bộ quy tắc ${esc(R.phien_ban)} (hiệu lực ${esc(R.ngay_hieu_luc)}) · dữ liệu phiên bản ${S.PHIEN_BAN_DU_LIEU}</small></p>
    <p><small>Đây là công cụ tự theo dõi, không phải tư vấn tài chính hay pháp lý. App không giới thiệu khoản vay và không nhận hoa hồng. Ngưỡng là gợi ý, chưa được hiệu chỉnh bằng dữ liệu thật.</small></p></div>`;
}

// ---------- vẽ + sự kiện ----------
const MAN = { tong_quan: manTongQuan, khoan: manKhoan, the: manThe, ho_so: manHoSo, thu_mua: manThuMua, du_lieu: manDuLieu };
// Dải trạng thái ở mọi màn (trừ Tổng quan): người dùng thấy mức ngay sau khi nhập, không phải tìm tab.
function daiTrangThai() {
  if (tab === "tong_quan") return "";
  if (!coHoSo()) return `<div class="dai">Chưa có thu nhập nên chưa tính được cảnh báo. <button class="b" data-tab="ho_so">Nhập hồ sơ</button></div>`;
  const { loi, kq } = tinh();
  if (loi) return `<div class="dai">Dữ liệu có lỗi, chưa tính được. <button class="b" data-tab="tong_quan">Xem lỗi</button></div>`;
  return `<div class="dai">Mức cảnh báo chung: ${badge(kq.muc_tong)} · trả nợ ${pt(kq.dsr)} thu nhập <button class="b" data-tab="tong_quan">Xem chi tiết</button></div>`;
}
function ve() {
  const canh = ui.canhBaoNap ? hopLoi(ui.canhBaoNap, "Dữ liệu lưu trước đây bị hỏng, đã cất riêng một bản và bắt đầu trống:") : "";
  $man.innerHTML = canh + daiTrangThai() + MAN[tab]();
  document.querySelectorAll(".tab button").forEach((b) => (b.dataset.tab === tab ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current")));
}
function doiTab(t) { tab = t; ui = {}; ve(); $man.focus(); window.scrollTo(0, 0); }

function khiBam(e) {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.tab) return doiTab(b.dataset.tab);
  const i = +b.dataset.i, loai = b.dataset.loai, act = b.dataset.act;
  switch (act) {
    case "them": ui = { sua: -1, loai }; break;
    case "sua": ui = { sua: i, loai }; break;
    case "huy": ui = {}; break;
    case "xoa": ui = { xoa: `${loai}${i}` }; break;
    case "xoa-that": st[loai].splice(i, 1); luu(); ui = {}; break;
    case "tra-ky": st.khoan[i].ky_da_tra = Math.min((st.khoan[i].ky_da_tra ?? 0) + 1, st.khoan[i].so_ky); luu(); break;
    case "tre": { const D = R.danh_muc.dang_tre_han; st.khoan[i].dang_tre_han = R.nhom.tre_han.includes(st.khoan[i].dang_tre_han) ? D[0] : R.nhom.tre_han[0]; luu(); break; }
    case "tre-the": { const D = R.danh_muc.dang_tre_han; st.the[i].the_tre_han = R.nhom.tre_han.includes(st.the[i].the_tre_han) ? D[0] : R.nhom.tre_han[0]; luu(); break; }
    case "ve-goi-y": st.nguong = {}; luu(); ui = { daLuu: "nguong" }; break;
    case "dong-thu": ui = { mucSoc: ui.mucSoc }; break;
    case "soc": ui = { ...ui, mucSoc: +b.dataset.m }; break;
    case "xuat": return xuatFile();
    case "xoa-het": ui = { xacNhanXoaHet: true }; break;
    case "huy-xoa-het": ui = {}; break;
    case "xoa-het-that": localStorage.removeItem(S.KHOA); st = S.rong(); ui = { thongBaoNhap: { ok: "Đã xóa hết dữ liệu trên máy này." } }; break;
    default: return;
  }
  ve();
}

function khiGui(e) {
  e.preventDefault();
  const f = e.target;
  if (f.id === "f-khoan") {
    const k = docKhoan(f), loi = E.validate(HO_SO_GIA, [k], [], {});
    if (loi.length) { ui = { ...ui, nhap: k, loiForm: loi }; return ve(); }
    if (ui.sua === -1) st.khoan.push(k); else st.khoan[ui.sua] = k;
    luu(); ui = {};
  } else if (f.id === "f-the") {
    const t = docThe(f), loi = E.validate(HO_SO_GIA, [], [t], {});
    if (loi.length) { ui = { ...ui, nhap: t, loiForm: loi }; return ve(); }
    if (ui.sua === -1) st.the.push(t); else st.the[ui.sua] = t;
    luu(); ui = {};
  } else if (f.id === "f-thu-mua") {
    const k = docKhoan(f);
    ui = { thuMuaNhap: k, thuMua: k, mucSoc: ui.mucSoc };
  } else if (f.id === "f-thu-soc") {
    const v = docSo(new FormData(f), "muc_soc");
    ui = { ...ui, mucSoc: v === undefined ? null : v / 100 };
  } else if (f.id === "f-ho-so") {
    const fd = new FormData(f);
    const h = { thu_nhap_thang: docSo(fd, "thu_nhap_thang"), ngay_nhan_luong: docSo(fd, "ngay_nhan_luong") };
    for (const k of ["chi_thiet_yeu", "tien_du_phong"]) { const v = docSo(fd, k); if (v !== undefined) h[k] = v; }
    const loi = E.validate(h, [], [], {});
    if (loi.length) { ui = { loiHoSo: loi, nhapHoSo: h }; return ve(); }
    st.ho_so = h; luu(); ui = { daLuu: "ho_so" };
  } else if (f.id === "f-nguong") {
    const fd = new FormData(f), ng = {};
    for (const k of Object.keys(R.nguong)) {
      if (R.khoa.includes(k)) continue;
      const v = docSo(fd, k);
      const gt = v === undefined ? NaN : tuO(k, v);
      if (gt !== R.nguong[k]) ng[k] = gt;            // chỉ lưu ngưỡng khác gợi ý
    }
    const loi = E.validate(HO_SO_GIA, [], [], ng).filter((l) => l.loai === "nguong");
    if (loi.length) { ui = { loiNguong: loi, nhapNguong: ng }; ve(); return; }
    st.nguong = ng; luu(); ui = { daLuu: "nguong" };
  }
  ve();
}
function xuatFile() {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([S.xuat(st, R.phien_ban)], { type: "application/json" }));
  a.download = `canh-bao-no_${new Date().toISOString().slice(0, 10)}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
async function khiChonFile(e) {
  const file = e.target.files[0];
  if (!file) return;
  const r = S.nhap(await file.text(), E, R.phien_ban);
  if (r.ok) {
    st = r.state; luu();
    ui = { thongBaoNhap: { ok: `Đã nhập: ${st.khoan.length} khoản, ${st.the.length} thẻ${r.khac_quy_tac ? " (file từ bộ quy tắc khác, đã tính lại theo " + R.phien_ban + ")" : ""}.` } };
  } else ui = { thongBaoNhap: { loi: r.loi } };
  e.target.value = "";
  ve();
}

async function khoiDong() {
  try {
    const tai = async (p) => { const r = await fetch(p); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
    [R, M] = await Promise.all([tai("../rules.json"), tai("../messages.json")]);
  } catch (err) {
    $man.innerHTML = `<div class="khoi loi" role="alert"><b>Không tải được bộ quy tắc (rules.json, messages.json).</b>
      <p>App không chạy với ngưỡng mặc định ngầm. Chạy <code>python -m http.server --bind 127.0.0.1</code> ở thư mục gốc dự án rồi mở <code>http://localhost:8000/web/</code>.</p>
      <p><small>${esc(err.message)}</small></p></div>`;
    return;
  }
  E = taoEngine(R, M);
  st = napLuu();
  document.getElementById("pb").textContent = `Quy tắc ${R.phien_ban}`;
  document.querySelector(".tab").addEventListener("click", khiBam);
  $man.addEventListener("click", khiBam);
  $man.addEventListener("submit", khiGui);
  $man.addEventListener("change", (e) => e.target.id === "nhap-file" && khiChonFile(e));
  $man.addEventListener("keydown", (e) => { if (e.target.matches("label[for='nhap-file']") && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); e.target.click(); } });
  ve();
}
khoiDong();
