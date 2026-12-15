# Dự án: Hệ thống cảnh báo sớm nợ cá nhân (Personal Debt EWS)

Chủ dự án: Nguyễn Đức Huy Hoàng — sinh viên Fintech, PTIT. Định hướng nghề: quản trị rủi ro tài chính (Risk Analyst / Model Validation).
Ngôn ngữ làm việc: tiếng Việt. Ưu tiên câu trả lời ngắn, thực dụng, ra sản phẩm dùng được ngay.

## Mục tiêu dự án
- Người dùng (18–30 tuổi) chỉ nhập các khoản chi/nghĩa vụ rủi ro: mua trước trả sau (BNPL), thẻ tín dụng, app vay, trả góp, vay người quen.
- Hệ thống tính chỉ số và cảnh báo Xanh/Vàng/Đỏ dựa trên thu nhập. Từ 3.0.0 thêm mức **Cam** giữa Vàng và Đỏ (D08: Vàng nhắc ít, Cam nhắc nhiều).
- **Mục tiêu sản phẩm: cá nhân hóa theo người dùng (D07).** Ngưỡng theo luật (20%/năm, ≥100% ngoài TCTD) khóa; ngưỡng còn lại người dùng tự đặt trong khoảng cho phép, mặc định = gợi ý kèm nguồn, luôn hiện song song mức theo ngưỡng gợi ý. Lãi suất do hệ thống tính, người dùng không nhập. Mọi tính năng mới phải trả lời "cá nhân hóa thế nào".
- Thông điệp với nhà tuyển dụng: **không phải "tôi thích code"**, mà "tôi tự viết đặc tả, tự làm chuẩn đối chiếu, và kiểm soát được code do AI viết" — giống quy trình model validation ở ngân hàng.

## Nguồn sự thật (đọc trước khi sửa logic)
- Repo GitHub (công khai, 13/12/2026): https://github.com/nguyenduchuyhoanghoithue-cmyk/du-an-ca-nhan-1-canh-bao-som-no-ca-nhan — dữ liệu khảo sát gốc nằm trong `.gitignore`, không bao giờ đưa lên.
- Đặc tả đầy đủ (Claude Doc): https://claude.ai/artifact/7sJEduNyKpU1dDnce5VUnk
- Template V0 trên Google Sheets (**đóng băng, D18 — web là bản chính**; quy tắc **4.0.0**, D07–D12: mức Cam, ngưỡng tự đặt, lời nhắn, số tiền thực nhận đã trừ phí, kỳ đã trả không tính kỳ trễ, **sheet Thẻ tín dụng + R09**; tải lên 12/12/2026): https://docs.google.com/spreadsheets/d/1BbFv-HDwi2NC7QWGyOGEPydu9XaP5bZxIL011tBYg8c/edit
  - Link gửi người khảo sát (ép tạo bản sao): https://docs.google.com/spreadsheets/d/1BbFv-HDwi2NC7QWGyOGEPydu9XaP5bZxIL011tBYg8c/copy — chỉ dùng được sau khi bật chia sẻ "Bất kỳ ai có đường liên kết: Người xem".
- Template 3.0.3 (KHÔNG gửi nữa): https://docs.google.com/spreadsheets/d/1Iozbb2gCihxrh3LdtkEwsOfEPvjljcoxWaNwKHL4LNw/edit
- Template 3.0.2 (KHÔNG gửi nữa): https://docs.google.com/spreadsheets/d/1_rqRuiFdyQTa_yTB7SGv0ktXo3Z1IXsrlukY2W0fVqg/edit
- Template 3.0.1 khảo sát đợt 2 (KHÔNG gửi nữa): https://docs.google.com/spreadsheets/d/1WreDILk9TTjHhDD_8V-iZHjqPn39NABZCselFUQhWks/edit
- Template 3.0.1 bản đầu (Góp ý cũ 5 câu, KHÔNG gửi): https://docs.google.com/spreadsheets/d/1_a3nNJ0hWN2UMAhuFHtxqBAcDyGyP-Q3nVBmflus1Y4/edit
- Template 3.0.0 (chưa có lời nhắn, KHÔNG gửi): https://docs.google.com/spreadsheets/d/1K7dcpLl1QLzT5xK3iNkLqS16C51DJd-QWMAEXBfIs7E/edit
- Template 2.0.0 (KHÔNG gửi nữa): https://docs.google.com/spreadsheets/d/1uhMlFtvZwaJQ3FVaMcOZ3BE1bIyIEtQhNj91r2zgWaQ/edit
- Template 2.0.0 lỗi L21 (KHÔNG gửi): https://docs.google.com/spreadsheets/d/1GKt9s7wiphxfFY5f_fO1rlU0egJICYCS97F-NXOGsMA/edit
- Template V0 quy tắc 1.0.0 (KHÔNG gửi nữa): https://docs.google.com/spreadsheets/d/1ABEKkWlFCRhOrkYux-OhV1rrSLhbIQEflcDg3sGe7ZQ/edit
- Template V0 **cũ nhất** (trước sửa L01–L03, KHÔNG gửi nữa): https://docs.google.com/spreadsheets/d/1_7wszLcvpLigsFjg9-7IyMYY-HNxdPO8PlGxuw9lKQM/edit
- Dữ liệu giả lập 200 người: https://docs.google.com/spreadsheets/d/1lSnGQ0UVNP_lLbArjIOWOTQoXvc9R7e9hp_WhITc29M/edit
- Bản đặc tả offline: `SPEC.md` (đồng bộ với Claude Doc tới quy tắc 5.1.0, D16, 14/12/2026; sơ đồ flow chỉ có trên Doc).
- Mọi thay đổi quy tắc → sửa đặc tả trước, rồi mới sửa sheet/code.

## Mô hình dữ liệu
- **Hồ sơ**: thu_nhap_thang, ngay_nhan_luong (1–31), chi_thiet_yeu (tùy chọn), ngưỡng (mặc định bên dưới).
- **Khoản nghĩa vụ** (mỗi khoản 1 dòng, trả theo tháng): loai; ben_cho_vay; ten; so_tien_nhan; so_ky; tien_moi_ky; ngay_den_han (1–31); muc_dich; ky_da_tra; dang_tre_han. Danh mục giá trị + nhóm (`tctd`, `vay_tra_no`, `tre_han`): xem `rules.json` (D06).
- Khoản "đang mở" = so_ky − ky_da_tra > 0.
- `tien_du_phong` (D16, 5.1.0, hồ sơ, tùy chọn): tiền dự phòng cho thử sốc thu nhập.
- `kieu_tra` (D15, 5.0.0, tùy chọn): "Trả đều" (mặc định) hoặc "Trả lãi, gốc cuối kỳ" (tien_moi_ky = tiền lãi; kỳ cuối trả thêm gốc = so_tien_nhan). Sheet: cột T (nhập), U (tiền kỳ tới).

## Công thức
- M = tổng tien_moi_ky của khoản đang mở; DSR = M / thu nhập.
- Lãi suất thật/năm (APR): giải r từ so_tien_nhan = Σ_{k=1..n} tien_moi_ky/(1+r)^k; APR = (1+r)^12 − 1. Nếu so_ky×tien_moi_ky = so_tien_nhan → APR = 0 (không giải IRR); nếu < → chặn nhập (T11, D03). Sheet dùng RATE().
- Chi phí vay = so_ky×tien_moi_ky − so_tien_nhan.
- Gốc cuối kỳ (D15): APR = (1 + tien_moi_ky/so_tien_nhan)^12 − 1, không chặn T11, chi phí = so_ky×tien_moi_ky; tiền kỳ tới = lãi + gốc khi còn đúng 1 kỳ; M, R02, R05 dùng tiền kỳ tới.
- Dồn hạn: khoản có 1 ≤ (ngay_nhan_luong − ngay_den_han) mod 30 ≤ 7; tỷ lệ = tổng tien_moi_ky các khoản đó / thu nhập. (shortcut: chu kỳ 30 ngày gần đúng.)

## 9 quy tắc (quy tắc 5.1.0 — ngưỡng gợi ý, người dùng chỉnh trong khoảng; R04 khóa)
| Mã | Điều kiện | Mức |
|---|---|---|
| R01 | DSR ≥ 30% / ≥ 40% / ≥ 50% (V0: chỉ tháng hiện tại; V1 thêm tháng tới khi có lịch trả) | Vàng / Cam / Đỏ |
| R02 | ≥5 khoản đang mở có tiền/kỳ < 1tr, hoặc tổng còn phải trả của chúng ≥ 1 tháng thu nhập; đủ cả hai → Cam | Vàng / Cam |
| R03 | APR cao nhất ≥ 20% / ≥ 35% / ≥ 50% | Vàng / Cam / Đỏ |
| R04 | Bên cho vay không phải TCTD và APR > 20% → Vàng; ≥ 100% → Đỏ (khóa, theo luật) | Vàng / Đỏ |
| R05 | Dồn hạn ≥ 15% / ≥ 25% thu nhập | Vàng / Cam |
| R06 | Nợ tăng 3 tháng liên tiếp — **chưa áp dụng ở V0** (cần lịch sử) | — |
| R07 | Có khoản **đang mở** mục đích "Trả khoản khác" | Đỏ |
| R08 | Có khoản đang trễ hạn (cả thẻ) | Đỏ |
| R09 | Thẻ tín dụng: trả ≤ tiền lãi sao kê → Đỏ; trả hết > 24 tháng → Vàng (D12) | Vàng / Đỏ |
Mức tổng = mức nặng nhất. Cơ sở pháp lý: trần 20%/năm (Điều 468 BLDS 2015, TCTD được miễn); ≥ 5 lần trần là ngưỡng hình sự (Điều 201 BLHS). Câu chữ R04 **tạm chấp nhận khi chưa có người duyệt pháp lý (D14)**; app là bản tham khảo, chỉ phải duyệt trước khi đưa vào kinh doanh (15/12/2026).

## Ca kiểm thử chuẩn (thu nhập 15tr, ngày lương 10)
- T01: 1 + 1,5 + 2,5tr/tháng → DSR 33,3%, Vàng. T02: thêm 3tr → 53,3%, Đỏ.
- T03: nhận 1,2tr, 6×230k → APR ≈ 62,8%, Đỏ, chi phí 180k.
- T04: 3tr, 6×550k → ≈ 39,2%, **Cam** (3.0.0; 2.x là Vàng). T05: cá nhân 2tr, 3×700k → ≈ 34,2%, R03+R04 Vàng.
- T06: BNPL 1,2tr, 6×200k → APR 0. T07: 5 khoản × 400k → R02 Vàng, DSR 13,3%.
- T08: 3 khoản đến hạn ngày 3–5, tổng 2,4tr → dồn hạn 16%, R05. T09: mục đích trả khoản khác → R07 Đỏ.
- T10: kiểm tra trước khi mua +2tr → 33,3% → 46,7%, không lưu. T11: nhập sai bị chặn. T12: so_ky = 1 không lỗi chia.
- T13 (D10): trả góp 0% 1,8tr, 6×300k, phí 5% → nhập thực nhận 1,71tr → APR ≈ 19,4%, chi phí 90k; nhập giá gốc → APR 0.
- T18 (D15): cá nhân nhận 5tr, 12 kỳ × 800k lãi, gốc cuối → APR ≈ 493,6% (nhập Trả đều chỉ ra 281,6%), R03+R04 Đỏ. T19: đã trả 11 kỳ → kỳ tới 5,8tr, DSR 38,7% Vàng. T20: 2 kỳ × 100k lãi, gốc 5tr → không chặn, APR ≈ 26,8%. T21: kieu_tra lạ → chặn.
- Thử sốc (D16, công thức 9, chỉ web): T22 T01 sốc 20% → DSR 41,7% Cam, mức chung lưu vẫn Vàng. T23 sốc 40% → Đỏ. T24 sốc 100%, chi 4tr, dự phòng 20tr → trụ 2 tháng. T25 → ∞ (hết nợ thì dư). T26 dự phòng 60tr → 7 tháng. T27 T19 sốc 70% → 0 tháng. T28 thẻ T15, dự phòng 2tr → 4 tháng. T29 chặn.
- Thẻ (D12, `CARDS` trong `cases.py`): T14 dư nợ 20tr, lãi sao kê 500k, trả 1tr → APR ≈ 34,5%, 29 tháng, R09 Vàng. T15 trả 500k → không trả hết, R09 Đỏ. T16 lãi 0, trả 5tr → 4 tháng. T17 nhập sai bị chặn.

## File trong thư mục
- `build.py` — sinh template V0 `.xlsx` (6 sheet: Hướng dẫn, Hồ sơ, Khoản nợ, Thẻ tín dụng, Cảnh báo, Góp ý). `python build.py ews.xlsx`; `--test T01..T09|T11|T12` nạp dữ liệu ca kiểm thử từ `cases.py`.
- `gen.py` — sinh dữ liệu giả lập + "Đáp án" tính bằng Python độc lập (oracle). `python3 gen.py data.xlsx 200 42` (seed cố định).
- `ews.xlsx`, `data.xlsx` — output tương ứng.
- `oracle.py` — oracle độc lập với sheet: `validate` (chặn T11), `irr_apr`, `chi_phi_vay`, `evaluate`. `gen.py` dùng nó để sinh "Đáp án".
- `cases.py` — đầu vào ca chuẩn (T01–T12), dùng chung cho `build.py --test` và test.
- `test_oracle.py` — 64 test (T01–T29 + ca biên + L18/D06 + hồi quy khảo sát S09). Chạy: `python test_oracle.py` (thoát mã 1 nếu trượt). Phải đạt hết trước khi sửa sheet/sinh dữ liệu.
- `messages.json` — câu nhắn theo quy tắc × mức (D09): ≥ 3 câu/ô, chỗ trống `{dsr}` `{apr}` `{don_han}` `{so_khoan_nho}`, dòng `tro_giup` cho mọi Đỏ, `tu_cam`, `tan_suat`. `loi_nhan.py` = oracle điền câu; `test_loi_nhan.py` 14 test. Sheet dùng câu số 1 (cột "Lời nhắn").
- `rules.json` — **nguồn duy nhất** của ngưỡng, danh mục, nhóm (`tctd`, `vay_tra_no`, `tre_han`), đồng nghĩa + trạng thái áp dụng R01–R08, có `phien_ban` (D04). `build.py` và `gen.py` đọc từ đây; sheet và dữ liệu in phiên bản. Không viết cứng ngưỡng trong code.
- `SURVEY_V0.md` — kết quả khảo sát V0 (ẩn danh S01–S10). `SURVEY_V2.md` — đợt 2 (S11–S20, quy tắc 3.0.1).
- `DECISIONS.md` — nhật ký quyết định (D01, D02…) và bảng vấn đề chờ chốt (P…).
- `ISSUES.md` — nhật ký lỗi (L01…): mục theo ngày `# 📅 dd/mm/yyyy`, mức 🔴/🟡/⚪, cách phát hiện, trạng thái (ghi ngày sửa).
- `JOURNAL.md` — nhật ký dự án + thí nghiệm (E01…) theo ngày `# 📅 dd/mm/yyyy`: đã làm, thí nghiệm (giả thuyết → cách làm → kết quả → kết luận), tiếp theo. Cuối mỗi phiên làm việc phải thêm mục.
- Quyết định lớn (lộ trình, kiến trúc, phạm vi, quy trình) trong `DECISIONS.md` dùng `# 🔴 <span style="color:#c00">Dxx — …</span>`; quyết định thường dùng `## 🔹 Dxx — …`.
- Biến mới → đăng ký trong mục "Danh mục biến" của `SPEC.md` trước khi dùng; theo 5 quy tắc mở rộng ở đó.
- Windows: lệnh là `python` (không phải `python3`); đặt `PYTHONIOENCODING=utf-8` trước khi chạy `gen.py`, nếu không sẽ crash ở `print` (file vẫn được lưu).
- `gen_golden.py` → `golden.json` (265 ca + 1499 ca thử sốc, đáp án oracle cho engine V1; `--check` thoát mã 1 nếu đáp án trôi). `web/test_engine.mjs` — test engine V1 (`node web/test_engine.mjs`). Giao diện: `web/index.html`, `app.js`, `style.css`; lưu/xuất/nhập: `web/store.js` + `web/test_store.mjs` (W05, W06). Chạy app: `python -m http.server --bind 127.0.0.1` ở gốc (bind bắt buộc: thư mục gốc có dữ liệu khảo sát, không mở ra mạng LAN), mở `http://localhost:8000/web/`. Bộ ca dùng chung: `cases.doi_chieu()`.
- `verify_sheet.py` — đối chiếu tự động sheet (LibreOffice tính lại) với oracle: ca chuẩn + ca biên + toàn bộ người trong `data.xlsx`. Chạy: `python verify_sheet.py` (~45 giây, thoát mã 1 nếu lệch). Cần LibreOffice (đã cài, `C:\Program Files\LibreOffice`). Lưu ý: hàm MAXIFS phải ghi `_xlfn.MAXIFS` trong openpyxl. LibreOffice ≠ Google Sheets (L21: Sheets không tự mở rộng mảng) → sau mỗi lần tải template phải thử tay T01/T11 trên Sheets.

## Trạng thái hiện tại
- **D17 (16/12/2026): TẠM NGỪNG PHÁT TRIỂN, CỦNG CỐ WEB.** Không thêm quy tắc/kiểu trả/biến/màn mới; bộ quy tắc đứng ở 5.1.0; mọi mục "Chờ chốt" (P…) và V2/V2.5/V3 tạm hoãn. Việc củng cố theo thứ tự: (1) `VALIDATION.md` báo cáo kiểm định; (2) dọn bảng Chờ chốt, chốt vai trò Sheets; (3) CI GitHub Actions; (4) căn cứ ngưỡng; (5) độ nhạy ngưỡng; (6) hạn chế số thực; (7) giao diện theo mockup, không đổi engine.
- [x] Đặc tả V0 xong.
- [x] Template Google Sheets V0 xong, T01–T09 đúng.
- [x] Dữ liệu giả lập 200 người (120 có nợ, 256 khoản; quy tắc 3.0.1: Xanh 102 / Vàng 17 / Cam 16 / Đỏ 65). Sheet khớp oracle 264/264 ca (5.0.0, 13/12; trước đó 257/257 ở 4.0.0, gồm 15 ca thẻ + 8 ca biên L25–L27) (`verify_sheet.py`, 13/12/2026; so cả mức theo ngưỡng gợi ý và lời nhắn).
- [x] **D01:** sửa lỗi logic trước khi khảo sát. ~~Chốt P01–P03~~ (xong, D03) → ~~test T01–T12 + ca biên~~ → ~~sửa L01–L04~~ (xong 11/12) → ~~kiểm sheet bằng tính toán thật~~ (`verify_sheet.py` 216/216, 11/12) → ~~tải `ews.xlsx` 2.0.0 lên Google Sheets~~ (11/12) → ~~thử vài ca trên Sheets~~ (2.0.0: 3/3; 3.0.0: 4/4; 3.0.1: 2/2, 12/12).
- [x] 3.0.0–3.0.1 (D07 cá nhân hóa, D08 mức Cam, D09 lời nhắn): xong 12/12/2026.
- [x] Khảo sát V0: 10 hồ sơ (D05, nguồn do chủ dự án xác nhận) → `SURVEY_V0.md`. Xanh 2 / Vàng 3 / Đỏ 5; công thức khớp 10/10; vấn đề nằm ở đầu vào (L18, P05, P06–P10).
- [x] Khảo sát đợt 2: 10 hồ sơ (S11–S20, nguồn do chủ dự án xác nhận, xem L22) → `SURVEY_V2.md`. Xanh 2 / Vàng 3 / Cam 2 / Đỏ 3; sheet khớp oracle 10/10; 2/10 sửa ngưỡng DSR trong khoảng. Ưu tiên tiếp: ~~P10~~ (D10, 3.0.2) → ~~P08~~ (D12, 4.0.0) → P06/P07/P09, ~~P15~~ (D11, 3.0.3), P16. File đổi tên S11–S20 (bỏ họ tên).
- [ ] V1: web local (dữ liệu lưu trên máy, không đăng nhập, không server), dùng `gen.py` làm bộ kiểm thử hồi quy. **D13 + đặc tả V1 xong (13/12/2026)**: HTML + JS thuần, `web/engine.js` độc lập, kiểm bằng `golden.json` do oracle sinh (nghiệm thu W01–W07 trong `SPEC.md`). Engine xong (13/12): `web/engine.js` viết độc lập chỉ từ SPEC (phiên riêng), khớp `golden.json` **258/258**; tìm ra L25–L28 (đã sửa; biên R04 không kiểm được bằng dữ liệu, ghi L26). Giao diện xong (13/12): `web/index.html`, `app.js`, `style.css`, `store.js`; W01–W08 đạt (W05 thử cả trên giao diện, E19; W08 thử sốc D16, E20). L29: chạy máy chủ phải `--bind 127.0.0.1`. **Đã lên GitHub Pages (P17, 15/12/2026): https://nguyenduchuyhoanghoithue-cmyk.github.io/du-an-ca-nhan-1-canh-bao-som-no-ca-nhan/web/**
- [ ] V2: **(tạm hoãn, D17)** nhắc hạn + engine cân bằng nợ tất định (mô phỏng dòng tiền, avalanche/snowball, "dồn thêm X thì sao"), có oracle và test.
- [ ] V2.5 (D02): **(tạm hoãn, D17)** LLM chỉ giải thích kết quả engine V2 và hỏi gợi nhắc khoản bị quên; không tự tính. Điều kiện bắt đầu và bộ kiểm định LLM: xem `DECISIONS.md`.
- [ ] V3: **(tạm hoãn, D17)** phân tích hành vi, R06, hiệu chỉnh ngưỡng bằng dữ liệu thật.

## Quản trị mô hình (D04, chi tiết trong `SPEC.md`)
- Phiên bản bộ quy tắc `MAJOR.MINOR.PATCH`: MAJOR = đổi logic / thêm-bỏ quy tắc; MINOR = đổi ngưỡng; PATCH = đổi câu chữ.
- Quy trình đổi quy tắc: ghi `DECISIONS.md` → sửa đặc tả → sửa/thêm test → sửa `rules.json` + tăng phiên bản → chạy test → sinh lại `ews.xlsx`/`data.xlsx` → đối chiếu sheet → tải template mới lên Google Sheets.
- Oracle (`gen.py`) chỉ dùng chung `rules.json` với sheet/engine; phần tính viết riêng.
- Lỗi mới → ghi `ISSUES.md`. Bản sao Google Sheets đã gửi không tự cập nhật.

## Quy tắc làm việc với AI (bắt buộc)
1. Đặc tả trước → viết test trước (T01–T12 + oracle) → AI viết code → chạy test → đối chiếu sheet.
2. Không đổi ngưỡng/quy tắc trong code mà không cập nhật đặc tả.
3. Ghi **nhật ký lỗi** (AI sai gì, phát hiện bằng cách nào) và **nhật ký quyết định** — đây là bằng chứng kỹ năng cho portfolio.
4. Mọi tính toán tiền/lãi phải có test.

## Dữ liệu & đạo đức
- Không thu thập dữ liệu nợ/lương của cá nhân cụ thể từ mạng. Dữ liệu giả lập phải ghi rõ "giả lập".
- Nguồn hợp lệ: khảo sát tự nguyện; Global Findex 2025 VN (World Bank, VNM_2024_FINDEX_v02_M); VHLSS (Cục Thống kê); Home Credit (Kaggle).
- Hiệu chỉnh dữ liệu giả lập: ~60% người trẻ có nợ tiêu dùng, ~25% hay quên/chậm trả (VNPAY 2025); thu nhập BQ lao động Q3/2026 = 9,2tr (Cục Thống kê).
- Sản phẩm: dữ liệu ở trên máy người dùng, có xuất/nhập JSON và nút xóa hết; không giới thiệu khoản vay, không nhận hoa hồng; giọng không phán xét; cảnh báo Đỏ kèm hướng dẫn liên hệ công an / trợ giúp pháp lý miễn phí. Tuân thủ Luật BVDLCN 91/2025/QH15 + NĐ 356/2025.
