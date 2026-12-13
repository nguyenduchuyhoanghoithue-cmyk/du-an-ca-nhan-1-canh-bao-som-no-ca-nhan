// Lưu trữ V1 (SPEC "Lưu trữ và file xuất"): file xuất = nội dung localStorage khóa `ews_v1`.
// Hàm thuần, không đụng DOM/localStorage (app.js lo phần đó). Test: web/test_store.mjs (W05, W06).
export const PHIEN_BAN_DU_LIEU = 1;
export const KHOA = "ews_v1";

const TRUONG = {
  ho_so: ["thu_nhap_thang", "ngay_nhan_luong", "chi_thiet_yeu", "tien_du_phong"],  // tien_du_phong tùy chọn (D16)
  khoan: ["loai", "ben_cho_vay", "ten", "so_tien_nhan", "so_ky", "tien_moi_ky", "ngay_den_han", "muc_dich", "ky_da_tra", "dang_tre_han", "kieu_tra"],  // kieu_tra tùy chọn (D15); thiếu = Trả đều, file cũ vẫn hợp lệ
  the: ["the_ten", "du_no_sao_ke", "tien_lai_sao_ke", "tra_moi_thang", "the_ngay_den_han", "the_tre_han"],
};
const chon = (o, ds) => Object.fromEntries(ds.filter((k) => k in o).map((k) => [k, o[k]]));
const laObj = (x) => x !== null && typeof x === "object" && !Array.isArray(x);

export const rong = () => ({ ho_so: {}, nguong: {}, khoan: [], the: [] });

export function xuat(s, phienBanQuyTac) {
  return JSON.stringify({ phien_ban_du_lieu: PHIEN_BAN_DU_LIEU, phien_ban_quy_tac: phienBanQuyTac,
    ho_so: s.ho_so, nguong: s.nguong, khoan: s.khoan, the: s.the }, null, 1);
}

// Sai bất kỳ chỗ nào → từ chối cả file; không sửa gì ngoài giá trị trả về.
export function nhap(chuoi, engine, phienBanQuyTac) {
  let f;
  try { f = JSON.parse(chuoi); } catch { return { ok: false, loi: ["File không phải JSON hợp lệ"] }; }
  if (!laObj(f)) return { ok: false, loi: ["File không đúng cấu trúc dữ liệu của app"] };
  if (f.phien_ban_du_lieu !== PHIEN_BAN_DU_LIEU)
    return { ok: false, loi: [`Phiên bản dữ liệu ${JSON.stringify(f.phien_ban_du_lieu)} không hỗ trợ (app đọc phiên bản ${PHIEN_BAN_DU_LIEU})`] };
  if (!laObj(f.ho_so) || !laObj(f.nguong ?? {}) || !Array.isArray(f.khoan) || !Array.isArray(f.the)
      || !f.khoan.every(laObj) || !f.the.every(laObj))
    return { ok: false, loi: ["File thiếu hoặc sai phần ho_so / nguong / khoan / the"] };
  const state = {
    ho_so: chon(f.ho_so, TRUONG.ho_so),
    nguong: { ...(f.nguong ?? {}) },
    khoan: f.khoan.map((k) => chon(k, TRUONG.khoan)),
    the: f.the.map((t) => chon(t, TRUONG.the)),
  };
  const loi = engine.validate(state.ho_so, state.khoan, state.the, state.nguong);
  if (loi.length) return { ok: false, loi: loi.map((l) => l.thong_bao) };
  // Quy tắc khác phiên bản: vẫn nhận (dữ liệu không đổi nghĩa), kết quả tính lại theo quy tắc hiện hành.
  return { ok: true, state, khac_quy_tac: f.phien_ban_quy_tac !== phienBanQuyTac };
}
