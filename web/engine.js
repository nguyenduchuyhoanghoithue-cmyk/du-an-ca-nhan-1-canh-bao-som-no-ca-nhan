// Engine V1 (SPEC "Đặc tả V1"): hàm thuần, không DOM, không localStorage. Viết độc lập từ SPEC.md (D04, D13).
// Ngưỡng, danh mục, nhóm đọc từ rules.json; câu nhắn từ messages.json. Không viết cứng ngưỡng.

export function taoEngine(rules, messages) {
  const MUC = rules.muc;                       // ["Xanh","Vàng","Cam","Đỏ"]
  const [XANH, VANG, CAM, DO] = MUC;
  const nang = (a, b) => (MUC.indexOf(a) >= MUC.indexOf(b) ? a : b);
  const QT = Object.keys(rules.quy_tac).filter((r) => rules.quy_tac[r].ap_dung);
  const DM = rules.danh_muc, NHOM = rules.nhom;
  const coSo = (x) => typeof x === "number" && Number.isFinite(x);
  const soNguyen = (x, a, b) => Number.isInteger(x) && x >= a && x <= b;

  // kieu_tra thiếu/null/"" = Trả đều (D15); giá trị lạ bị validate chặn.
  const kieuTra = (v) => (v == null || v === "" ? DM.kieu_tra[0] : v);
  const gocCuoi = (v) => NHOM.goc_cuoi_ky.includes(kieuTra(v));

  const ngBo = (nguong) => ({ ...rules.nguong, ...(nguong || {}) });

  function validate(hoSo, khoan = [], the = [], nguong = {}) {
    const loi = [];
    const ng = (m) => loi.push({ loai: "nguong", thong_bao: m });
    const dl = (m) => loi.push({ loai: "du_lieu", thong_bao: m });
    const N = ngBo(nguong);
    for (const [k, v] of Object.entries(nguong || {})) {
      if (!(k in rules.nguong)) { ng(`Ngưỡng lạ: ${k}`); continue; }
      if (rules.khoa.includes(k)) { if (v !== rules.nguong[k]) ng(`Ngưỡng ${k} theo luật, không sửa được`); continue; }
      const [a, b] = rules.khoang[k];
      if (!coSo(v) || v < a || v > b) ng(`Ngưỡng ${k} ngoài khoảng ${a}–${b}`);
      else if (rules.so_nguyen.includes(k) && !Number.isInteger(v)) ng(`Ngưỡng ${k} phải là số nguyên`);
    }
    for (const day of rules.thu_tu)
      for (let i = 1; i < day.length; i++)
        if (!(N[day[i - 1]] < N[day[i]])) ng(`Ngưỡng phải tăng dần: ${day[i - 1]} < ${day[i]}`);

    const h = hoSo || {};
    if (!coSo(h.thu_nhap_thang) || h.thu_nhap_thang <= 0) dl("Thu nhập tháng phải lớn hơn 0");
    if (!soNguyen(h.ngay_nhan_luong, 1, 31)) dl("Ngày nhận lương phải từ 1 đến 31");
    if (h.chi_thiet_yeu != null && (!coSo(h.chi_thiet_yeu) || h.chi_thiet_yeu < 0)) dl("Chi thiết yếu không được âm");
    if (h.tien_du_phong != null && (!coSo(h.tien_du_phong) || h.tien_du_phong < 0)) dl("Tiền dự phòng không được âm");

    (khoan || []).forEach((k, i) => {
      const t = `Khoản ${i + 1}`;
      for (const f of ["loai", "ben_cho_vay", "muc_dich"]) if (!DM[f].includes(k[f])) dl(`${t}: ${f} ngoài danh mục`);
      if (!DM.dang_tre_han.includes(k.dang_tre_han ?? DM.dang_tre_han[0])) dl(`${t}: dang_tre_han ngoài danh mục`);
      if (!DM.kieu_tra.includes(kieuTra(k.kieu_tra))) dl(`${t}: kiểu trả ngoài danh mục`);
      if (!coSo(k.so_tien_nhan) || k.so_tien_nhan <= 0) dl(`${t}: số tiền nhận phải > 0`);
      if (!soNguyen(k.so_ky, 1, 120)) dl(`${t}: số kỳ phải là số nguyên 1–120`);
      if (!coSo(k.tien_moi_ky) || k.tien_moi_ky <= 0) dl(`${t}: tiền mỗi kỳ phải > 0`);
      if (!soNguyen(k.ngay_den_han, 1, 31)) dl(`${t}: ngày đến hạn phải từ 1 đến 31`);
      if (!soNguyen(k.ky_da_tra ?? 0, 0, Number.isInteger(k.so_ky) ? k.so_ky : 120)) dl(`${t}: kỳ đã trả phải từ 0 đến số kỳ`);
      if (!gocCuoi(k.kieu_tra) && coSo(k.so_ky) && coSo(k.tien_moi_ky) && coSo(k.so_tien_nhan) && k.so_ky * k.tien_moi_ky < k.so_tien_nhan)
        dl(`${t}: tổng trả nhỏ hơn số tiền nhận (T11)`);
    });
    (the || []).forEach((x, i) => {
      const t = `Thẻ ${i + 1}`, lai = x.tien_lai_sao_ke ?? 0;
      if (!coSo(x.du_no_sao_ke) || x.du_no_sao_ke <= 0) dl(`${t}: dư nợ phải > 0`);
      if (!coSo(lai) || lai < 0 || !(lai < x.du_no_sao_ke)) dl(`${t}: tiền lãi phải từ 0 và nhỏ hơn dư nợ`);
      if (!coSo(x.tra_moi_thang) || x.tra_moi_thang <= 0) dl(`${t}: trả mỗi tháng phải > 0`);
      if (!soNguyen(x.the_ngay_den_han, 1, 31)) dl(`${t}: ngày đến hạn phải từ 1 đến 31`);
      if (!DM.dang_tre_han.includes(x.the_tre_han ?? DM.dang_tre_han[0])) dl(`${t}: trễ hạn ngoài danh mục`);
    });
    return [...loi.filter((l) => l.loai === "nguong"), ...loi.filter((l) => l.loai === "du_lieu")];
  }

  // Công thức 3: so_tien_nhan = Σ pay/(1+r)^k; APR = (1+r)^12 − 1. Chia đôi (f giảm theo r).
  function aprKhoan(P, n, pay, kieu_tra) {
    if (gocCuoi(kieu_tra)) return (1 + pay / P) ** 12 - 1;  // công thức 8: r = I/P
    if (n * pay === P) return 0;
    if (n * pay < P) throw new Error("Tổng trả nhỏ hơn số tiền nhận (T11)");
    const f = (r) => { let s = 0, d = 1; for (let k = 1; k <= n; k++) { d /= 1 + r; s += pay * d; } return s - P; };
    let lo = 0, hi = 1;
    while (f(hi) > 0) hi *= 2;
    for (let i = 0; i < 300 && hi - lo > 1e-15; i++) { const m = (lo + hi) / 2; if (f(m) > 0) lo = m; else hi = m; }
    return (1 + (lo + hi) / 2) ** 12 - 1;
  }

  // Công thức 7.
  function theChiSo(B, L, P) {
    const i = L / B, apr = (1 + i) ** 12 - 1;
    let so_thang;
    if (L === 0) so_thang = Math.ceil(B / P);
    else if (L < P) so_thang = Math.ceil(-Math.log(1 - L / P) / Math.log(1 + i));
    else so_thang = Infinity;
    return { apr, so_thang };
  }

  const tre = (v) => NHOM.tre_han.includes(v ?? DM.dang_tre_han[0]);

  function chiSo(hoSo, khoan, the, N) {
    const tn = hoSo.thu_nhap_thang, luong = hoSo.ngay_nhan_luong;
    const mo = (khoan || []).filter((k) => k.so_ky - (k.ky_da_tra ?? 0) > 0)
      .map((k) => {
        const con = k.so_ky - (k.ky_da_tra ?? 0), goc = gocCuoi(k.kieu_tra);
        return {
          ...k, apr: aprKhoan(k.so_tien_nhan, k.so_ky, k.tien_moi_ky, k.kieu_tra),
          ky_toi: goc && con === 1 ? k.tien_moi_ky + k.so_tien_nhan : k.tien_moi_ky,  // tien_ky_toi
          con_tra: con * k.tien_moi_ky + (goc ? k.so_tien_nhan : 0),
        };
      });
    const theMo = (the || []).filter((x) => x.du_no_sao_ke > 0)
      .map((x) => ({ ...x, ...theChiSo(x.du_no_sao_ke, x.tien_lai_sao_ke ?? 0, x.tra_moi_thang) }));
    const sat = (ngay) => { const d = (((luong - ngay) % 30) + 30) % 30; return d >= 1 && d <= N.don_han_so_ngay; };
    const M = mo.reduce((s, k) => s + k.ky_toi, 0) + theMo.reduce((s, x) => s + x.tra_moi_thang, 0);
    const donHan = mo.filter((k) => sat(k.ngay_den_han)).reduce((s, k) => s + k.ky_toi, 0)
      + theMo.filter((x) => sat(x.the_ngay_den_han)).reduce((s, x) => s + x.tra_moi_thang, 0);
    const nho = mo.filter((k) => k.ky_toi < N.khoan_nho_tien_ky);
    return {
      tn, mo, theMo, nho,
      so_khoan_mo: mo.length + theMo.length,
      M, dsr: M / tn,
      apr_max: Math.max(0, ...mo.map((k) => k.apr), ...theMo.map((x) => x.apr)),
      don_han: donHan / tn,
      so_khoan_nho: nho.length,
      con_nho: nho.reduce((s, k) => s + k.con_tra, 0),
      so_thang: Math.max(0, ...theMo.map((x) => x.so_thang)),  // ∞ nếu có thẻ trả ≤ lãi; 0 khi không có thẻ

    };
  }

  const bac = (x, ...cap) => cap.reduce((m, [nguong, muc]) => (x >= nguong ? muc : m), XANH);

  function mucQuyTac(c, N) {
    const m = {};
    m.R01 = bac(c.dsr, [N.dsr_vang, VANG], [N.dsr_cam, CAM], [N.dsr_do, DO]);
    const a = c.so_khoan_nho >= N.khoan_nho_so_khoan, b = c.so_khoan_nho > 0 && c.con_nho >= c.tn;
    m.R02 = a && b ? CAM : a || b ? VANG : XANH;
    m.R03 = bac(c.apr_max, [N.apr_vang, VANG], [N.apr_cam, CAM], [N.apr_do, DO]);
    m.R04 = c.mo.filter((k) => !NHOM.tctd.includes(k.ben_cho_vay))
      .reduce((s, k) => nang(s, k.apr >= N.apr_do_ngoai_tctd ? DO : k.apr > N.apr_tran_dan_su ? VANG : XANH), XANH);
    m.R05 = bac(c.don_han, [N.don_han_vang, VANG], [N.don_han_cam, CAM]);
    m.R07 = c.mo.some((k) => NHOM.vay_tra_no.includes(k.muc_dich)) ? DO : XANH;
    m.R08 = c.mo.some((k) => tre(k.dang_tre_han)) || c.theMo.some((x) => tre(x.the_tre_han)) ? DO : XANH;
    m.R09 = c.theMo.some((x) => x.tra_moi_thang <= (x.tien_lai_sao_ke ?? 0)) ? DO : c.so_thang > N.the_so_thang_vang ? VANG : XANH;
    return Object.fromEntries(QT.map((r) => [r, m[r] ?? XANH]));
  }

  function danhGia(hoSo, khoan = [], the = [], nguong = {}) {
    const N = ngBo(nguong), G = rules.nguong;
    const c = chiSo(hoSo, khoan, the, N);
    const muc = mucQuyTac(c, N);
    const muc_goi_y = mucQuyTac(chiSo(hoSo, khoan, the, G), G);
    const tong = (m) => Object.values(m).reduce(nang, XANH);
    return {
      so_khoan_mo: c.so_khoan_mo, M: c.M, dsr: c.dsr, apr_max: c.apr_max, don_han: c.don_han,
      so_khoan_nho: c.so_khoan_nho, so_thang: c.so_thang,
      muc, muc_tong: tong(muc), muc_goi_y, muc_tong_goi_y: tong(muc_goi_y),
      tu_dat: Object.keys(N).some((k) => N[k] !== G[k]),
    };
  }

  // Phần trăm làm tròn nửa lên đến số nguyên ("33%").
  const pct = (x) => `${Math.floor(x * 100 + 0.5)}%`;

  function loiNhan(kq, chon = (r, m, n) => Math.floor(Math.random() * n)) {
    const dien = { dsr: pct(kq.dsr), apr: pct(kq.apr_max), don_han: pct(kq.don_han), so_khoan_nho: String(kq.so_khoan_nho), so_thang: String(kq.so_thang) };
    const out = {};
    for (const [r, m] of Object.entries(kq.muc)) {
      const ds = messages.cau[r]?.[m];
      if (m === XANH || !ds) { out[r] = ""; continue; }
      let s = ds[chon(r, m, ds.length)].replace(/\{(\w+)\}/g, (_, k) => dien[k]);
      if (m === DO) s += " " + messages.tro_giup;
      out[r] = s;
    }
    return out;
  }

  // Công thức 9 (D16): thử sốc thu nhập — xem thử, không lưu.
  function thuSoc(hoSo, khoan = [], the = [], nguong = {}, muc_soc) {
    const [lo, hi] = rules.thu_soc.khoang;
    const loi = validate(hoSo, khoan, the, nguong).map((e) => e.thong_bao);
    if (!coSo(muc_soc) || muc_soc < lo || muc_soc > hi)
      loi.push(`Mức sốc phải trong khoảng ${Math.round(lo * 100)}–${Math.round(hi * 100)}%`);
    if (loi.length) return { loi };
    const Ys = hoSo.thu_nhap_thang * (1 - muc_soc), C = hoSo.chi_thiet_yeu ?? 0;
    const c = chiSo(hoSo, khoan, the, ngBo(nguong));
    const ket_qua = muc_soc < 1 ? danhGia({ ...hoSo, thu_nhap_thang: Ys }, khoan, the, nguong) : null;
    const du_thang_dau = Ys - C - c.M;
    // Tiền phải trả tháng t (N_t); N_1 = M.
    const con = (k) => k.so_ky - (k.ky_da_tra ?? 0);
    const N = (t) => c.mo.reduce((s, k) => s + (t <= con(k) ? k.tien_moi_ky + (gocCuoi(k.kieu_tra) && t === con(k) ? k.so_tien_nhan : 0) : 0), 0)
      + c.theMo.reduce((s, x) => s + (t <= x.so_thang ? x.tra_moi_thang : 0), 0);
    const H = Math.max(0, ...c.mo.map(con), ...c.theMo.filter((x) => x.so_thang !== Infinity).map((x) => x.so_thang));
    let Q = hoSo.tien_du_phong ?? 0, thang_tru_duoc = null;
    for (let t = 1; t <= H; t++) {
      Q += Ys - C - N(t);
      if (Q < -1e-6) { thang_tru_duoc = t - 1; break; }
    }
    if (thang_tru_duoc === null) {
      const d = Ys - C - c.theMo.filter((x) => x.so_thang === Infinity).reduce((s, x) => s + x.tra_moi_thang, 0);
      thang_tru_duoc = d >= 0 ? Infinity : H + Math.floor(Q / -d + 1e-9);
    }
    return { thu_nhap_soc: Ys, ket_qua, du_thang_dau, thang_tru_duoc };
  }

  return { validate, aprKhoan, theChiSo, danhGia, loiNhan, thuSoc };
}
