# Nhật ký dự án và thí nghiệm

Ghi theo ngày, mới nhất ở trên. Mỗi ngày gồm: **Đã làm** (diễn biến), **Thí nghiệm** (giả thuyết → cách làm → kết quả → kết luận), **D07 — cá nhân hóa (11/12/2026):** chủ dự án chốt mục tiêu sản phẩm là cá nhân hóa. Rà ngưỡng: chỉ 2/9 có luật làm căn cứ, DSR 30/50% là quy ước chưa kiểm nguồn, còn lại là phán đoán → mở P14 (tra nguồn). Ý thông báo thân thiện kiểu Duolingo → P11 (theo quy tắc × mức, Đỏ không đùa). Thử nối connector Google Sheets để sửa sheet tại chỗ: phiên này chưa nạp được, cần phiên mới.

**Tiếp theo**.
Lỗi phát hiện ghi ở `ISSUES.md`, quyết định ghi ở `DECISIONS.md`; ở đây chỉ dẫn mã (L.., D..).

**Phân vai các file ghi chép:**

| Câu hỏi | File |
| --- | --- |
| Hệ thống phải làm gì? Biến, công thức, quy tắc, flow sản phẩm | `SPEC.md` (bản gốc: Claude Doc) |
| Vì sao chọn như vậy? | `DECISIONS.md` |
| Cái gì sai, phát hiện thế nào, đã sửa chưa? | `ISSUES.md` |
| Đã làm gì, thử gì, kết quả ra sao, theo trình tự thời gian? | `JOURNAL.md` (file này) |
| Ngưỡng đang dùng là bao nhiêu, phiên bản nào? | `rules.json` |
| Trạng thái hiện tại, cách làm việc | `CLAUDE.md` |

---

# 📅 16/12/2026

**Đã làm:**
- Ghi P25 (quỹ trả nợ + nhắc qua lịch) từ hai người dùng mẫu; kiểm đối thủ trên trang hướng dẫn chính thức: Money Lover (nợ không có lãi/APR, nhắc hạn ở Bills, đúng ngày), MISA MoneyKeeper (không thấy nhắc hạn nợ), YNAB (sinking fund, Loan Planner), Undebt.it (nhắc trước hạn ở bản trả phí).
- **D17: tạm ngừng phát triển, củng cố web.** Lý do: phạm vi lan man; giá trị riêng của dự án là lớp đo rủi ro và quy trình kiểm chứng, không phải số tính năng.
- Chạy lại toàn bộ test trước khi viết báo cáo kiểm định: oracle 64/64, câu nhắn 14/14, golden khớp oracle, engine 265/265 + 1499/1499 thử sốc, lưu/xuất/nhập 7/7.
- Viết bản đầu `VALIDATION.md` (việc củng cố 1).
- Việc củng cố 2: dọn bảng "Chờ chốt" thành ba nhóm (đang củng cố P14; tạm hoãn 13 mục; đã đóng 7 mục, thêm P07 → D15, P12 đã áp dụng 3.0.0). **D18:** Google Sheets đóng băng ở 4.0.0, web là bản chính.

**Tiếp theo:** việc củng cố 3 (CI) → 4–6 → cập nhật `VALIDATION.md` → giao diện theo mockup.

---

# 📅 15/12/2026

**Đã làm:**
- D14 cập nhật: app là bản tham khảo, chưa kinh doanh → chỉ duyệt câu chữ pháp lý trước khi kinh doanh. Hoãn P20, P24 (kiểu trả nợ khác, lịch trả) vì làm mô hình phức tạp thêm nhiều.
- P17 chốt: bật GitHub Pages → https://nguyenduchuyhoanghoithue-cmyk.github.io/du-an-ca-nhan-1-canh-bao-som-no-ca-nhan/web/. Thêm `.nojekyll`. Thử trên link thật: tải bộ quy tắc 5.1.0, T01 ra Vàng 33,3%, mọi yêu cầu mạng chỉ tới github.io; xóa dữ liệu thử.

**Tiếp theo:** thử link trên điện thoại thật; gửi link cho người khảo sát đợt 3 (nhờ họ bấm Xuất file JSON để gửi lại); báo cáo một trang mang đi trợ giúp pháp lý; tải template 5.1.0 lên Google Sheets nếu còn dùng Sheets.

---

# 📅 13/12/2026

**Đưa dự án lên GitHub** (công khai, làm bằng chứng portfolio): https://github.com/nguyenduchuyhoanghoithue-cmyk/du-an-ca-nhan-1-canh-bao-som-no-ca-nhan. Thêm `README.md` (bảng bằng chứng kiểm soát) và `.gitignore`. Dữ liệu khảo sát gốc (2 thư mục + 3 file zip) không đưa lên; `SURVEY_V0.md`, `SURVEY_V2.md` (ẩn danh S01–S20) đưa lên theo quyết định của chủ dự án. Test chạy lại trước commit: 44/44 + 13/13. Cài GitHub CLI (`gh`) để tạo repo và push.

**Tách tiểu luận Big Data khỏi dự án:** bộ nhớ tự động chuyển sang thư mục repo nhóm; phiên tiểu luận đổi thư mục làm việc; thanh bên có 2 mục riêng.

**D13 + đặc tả V1:** chủ dự án đồng ý đề xuất → ghi D13 🔴 (HTML + JS thuần, một nguồn cấu hình, engine độc lập kiểm bằng `golden.json`, phạm vi ngang sheet 4.0.0) và P17 (GitHub Pages, chờ chốt). `SPEC.md` thêm mục "Đặc tả V1": kiến trúc, hàm engine, 6 màn hình, lưu trữ + file xuất (`phien_ban_du_lieu`), nghiệm thu W01–W07. Đồng bộ lên Claude Doc. Chưa đổi quy tắc → vẫn 4.0.0; chưa viết code.

**Test trước cho V1 (W01, W02):**
- Bộ ca đối chiếu chuyển từ `verify_sheet.py` vào `cases.doi_chieu()` để sheet và engine dùng chung một bộ; chạy lại verify: vẫn 249/249.
- `gen_golden.py` → `golden.json`: 250 ca (249 + T10 sau khi thêm khoản), 16 ca phải bị chặn (11 dữ liệu, 5 ngưỡng). Mỗi ca có đầu vào theo tên biến, APR từng khoản, chỉ số thẻ (∞ ghi `null`), kết quả 2 bộ ngưỡng, lời nhắn câu 0–2. `--check` sinh lại so với file: khớp (W02).
- `web/test_engine.mjs`: hợp đồng `taoEngine(rules, messages)` → `validate`, `aprKhoan`, `theChiSo`, `danhGia`, `loiNhan` (ghi vào SPEC + Claude Doc). Sai số số thực 1e-6; mức và lời nhắn so khớp tuyệt đối; kiểm cả loại lỗi chặn.

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E14 | Test engine bắt được cả "chưa có engine" lẫn "engine sai" | Chạy khi chưa có `engine.js`; rồi với engine giả trả toàn giá trị sai (xóa ngay sau) | Chưa có engine: TRƯỢT, mã 1. Engine giả: 0/250 ca khớp, mã 1 | Test có răng; sẵn sàng viết engine |

**Engine V1 (`web/engine.js`)** viết trong phiên riêng, chỉ đọc `SPEC.md`, `rules.json`, `messages.json`, `web/test_engine.mjs`, `DECISIONS.md`, `ISSUES.md` (không mở `oracle.py`, `loi_nhan.py`, `gen*.py`, `build.py`, `cases.py`, test Python). JS thuần, đọc mọi ngưỡng/danh mục/nhóm từ `rules.json`. APR giải bằng chia đôi. Kết quả `node web/test_engine.mjs` 250/250, `gen_golden.py --check` khớp. Chưa commit.

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E15 | SPEC đủ để viết engine khớp oracle mà không nhìn code oracle | Viết engine chỉ từ SPEC, chạy với golden; ca lệch phân loại (a) engine sai / (b) SPEC mơ hồ / (c) oracle sai; rồi cấy 15 lỗi vào engine để đo sức bắt của golden | Lần đầu **249/250**; lệch duy nhất T15: `so_thang` tổng khi thẻ trả không hết (SPEC không định nghĩa; golden ghi 0, `the_chi_so` ghi `null`) → loại (b), L25; engine theo golden → 250/250. Không ca nào loại (a) hay (c). Cấy lỗi: 11/15 bị bắt, 4 sống sót ở biên so sánh (R04 = 20%, R02 tổng = thu nhập, R09 = 24 tháng, làm tròn ,5) → L26. Đọc chéo SPEC–D12: thẻ có vào R02 không → L27 | Gần đủ: SPEC cho ra cùng logic với oracle ở 249/250 ca không cần nhìn code — bằng chứng đặc tả là nguồn sự thật thật. Hai lỗ hổng phải vá: một đầu ra chưa có định nghĩa (L25) và golden chưa có ca biên (L26) — 250/250 chưa chứng minh engine đúng ở biên |

**Sửa L25–L28 (đúng quy trình D04):** SPEC + Claude Doc trước (L25 `so_thang` = ∞, L27 thẻ không vào R02/R04/R07) → test trước (`test_oracle` thêm 3 test, sửa kỳ vọng T15; `test_loi_nhan` thêm ca làm tròn 37,5% → "38%"; trượt 2 đúng chỗ) → sửa oracle một dòng → 47/47, 14/14 → golden 256 ca (thêm 6 ca biên `cases.BIEN`) → phiên engine sửa engine theo SPEC mới. Phiên engine phát hiện lỗi nằm trong chính file test do phiên chính viết (L28).

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E16 | Ca biên mới khóa được 4 lỗi cấy còn sống ở E15 | Chạy lại 4 bản engine cài lỗi trên golden 256 ca | 3/4 trượt (R02 = thu nhập, R09 = 24 tháng, làm tròn ,5); R04 `>` 20% vẫn sống | R04 không kiểm được bằng dữ liệu: APR là nghiệm IRR nên không có khoản tiền nguyên nào cho đúng 20%, ngưỡng khóa theo luật. Chấp nhận, ghi L26. Bài học validation: có giới hạn của bộ đối chiếu thì phải ghi ra, không im lặng. Bổ sung (chủ dự án yêu cầu): cặp kề biên 6×175.710 / 6×175.711 (APR 19,9994% / 20,0018%) theo phân tích giá trị biên 2 giá trị → khóa vị trí biên R03/R04; golden 258, sheet 257/257 |

**Giao diện V1:** test trước `web/test_store.mjs` (trượt khi chưa có store) → `web/store.js` 7/7 (W05, W06) → `index.html`, `app.js`, `style.css` (6 màn, CSP chặn kết nối ngoài, escape chữ người dùng, dữ liệu lưu hỏng thì cất riêng không ghi đè) → thử trên trình duyệt tích hợp. Phát hiện L29–L32 khi thử, sửa ngay.

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E17 | Giao diện qua W03, W04, W07 | Nhập T01 qua form, Thử mua T10, T11 trong form, ngưỡng 90%, ngưỡng tự đặt 35%, T14, bật trễ hạn, xóa hết, dữ liệu lưu hỏng; khổ 375 px + máy tính; tab Network | T01 33,3% Vàng; T10 33,3% → 46,7%, Vàng → Cam, số khoản giữ 3 (W03); T11 và ngưỡng ngoài khoảng bị chặn, ngưỡng khóa không sửa được (W04); D07 hiện Xanh (của bạn) / Vàng (gợi ý); T14 34,5%, 29 tháng, R09 Vàng; Đỏ có khối trợ giúp; mọi yêu cầu mạng đều `localhost` (W07) | Đạt. W05 kiểm ở mức hàm (`test_store`), chưa bấm nút xuất/nhập thật vì cần tải file. Thử tay quan trọng: 4 lỗi (L29–L32) không test tự động nào bắt được, trong đó L29 là lỗi lộ dữ liệu |

**Chiều 13/12 — D14, P18, D15 (quy tắc 5.0.0):**
- Chủ dự án thử app với khoản thật, hỏi "800k trả theo tháng là trả lãi hay trả gốc" → lộ L34: mô hình chỉ hiểu trả đều, báo thấp khoản trả lãi gốc cuối kỳ (281,6% thay vì 493,6%/năm). Ghi P18 (quảng cáo bảo hiểm, hoãn sau V3), D14 (tạm chấp nhận câu chữ R04).
- D15 theo đúng quy trình D04: DECISIONS → SPEC (công thức 8, T18–T21) + Claude Doc → test trước (5 test mới trượt) → rules.json 5.0.0 + oracle → sheet (cột T kiểu trả, U tiền kỳ tới) → `gen.py` thêm 8 khoản gốc cuối (nguồn ngẫu nhiên riêng, khoản cũ giữ nguyên) → golden → engine (phiên độc lập, chỉ SPEC) → giao diện + store.

**E18 — Hai cách tính APR gốc cuối kỳ có khớp nhau không?**
- Giả thuyết: công thức đóng r = I/P (sheet, engine) khớp IRR chia đôi trên dòng tiền (oracle).
- Cách làm: oracle giải IRR trên dòng tiền có gốc kỳ cuối; sheet dùng (1+G/E)^12−1; engine viết độc lập từ SPEC.
- Kết quả: oracle 53/53, sheet 264/264, engine 265/265 lần chạy đầu, store 7/7. Phiên engine cài 4 lỗi: bắt 3 (bỏ gốc khỏi còn phải trả, R02 và R05 dùng tiền mỗi kỳ); lỗi "còn ≤ 1 kỳ" tương đương với "đúng 1 kỳ" trên khoản đang mở nên không phải lỗ hổng. Thử tay trên trình duyệt: T18 (493,6%, R03+R04 Đỏ) và T19 (DSR 38,7%) đúng.
- Kết luận: ba cách tính khớp. Phân bố mức của 200 người giả lập không đổi (Xanh 102 / Vàng 17 / Cam 16 / Đỏ 65).

**E19 — W05 trên giao diện thật: xuất → xóa hết → nhập lại có giữ nguyên dữ liệu không?**
- Giả thuyết: nút Xuất/Nhập cho ra đúng kết quả mà `test_store` đã kiểm ở mức hàm.
- Cách làm: trên trình duyệt tích hợp, nạp dữ liệu giả lập (T18 đã trả 11 kỳ, T04, thẻ T14). Bấm Xuất (bắt nội dung file thay vì tải xuống). Xóa hết qua nút. Đưa file vào ô Nhập. Thử thêm file hỏng JSON và file có tiền mỗi kỳ âm.
- Kết quả: file `canh-bao-no_2026-12-13.json` có 2 khoản, 1 thẻ và giữ `kieu_tra`. Sau khi nhập, dữ liệu lưu giống hệt từng byte so với file. Tổng quan trước và sau giống nhau (Đỏ, trả 7,35 triệu/tháng). File hỏng và file sai đều bị từ chối, có báo lỗi, dữ liệu cũ giữ nguyên. Dữ liệu lưu không hợp lệ (danh mục sai) được cất sang khóa `ews_v1_hong_*`, không bị ghi đè.
- Kết luận: W05 đạt trên giao diện. Bước bấm hộp chọn file của hệ điều hành chưa thử, vì trình duyệt tự động không mở được hộp này.

**Tối 13/12 — D16 thử sốc thu nhập (quy tắc 5.1.0):** ghi P23 (mục tiêu tiết kiệm tự cam kết, làm cùng V2), P24 (kiến trúc lịch trả). Chủ dự án chọn hướng khác biệt với thị trường: stress test cá nhân. Theo quy trình D04: D16 → SPEC (công thức 9, T22–T29, W08) → test trước (trượt) → oracle + `rules.json` 5.1.0 → golden → engine (phiên độc lập, chỉ SPEC) → store + giao diện. Mức sốc gợi ý 40% có nguồn: trợ cấp thất nghiệp 60% lương (Điều 39 Luật Việc làm 74/2025/QH15).

**E20 — Thử sốc có tính đúng và có làm đổi kết quả cũ không?**
- Giả thuyết: thêm thử sốc không đổi kết quả cảnh báo cũ; oracle (vòng lặp thô từng tháng) và engine (vòng lặp đến tháng H rồi công thức đóng) khớp nhau.
- Cách làm: so phần `ca` của golden trước/sau; thêm 1496 ca thử sốc (T22–T29 + mọi ca hợp lệ × 3 mức gợi ý, có/không chi và dự phòng); cấy 4 lỗi vào `thuSoc`; thử tay T22, T24, mức ngoài khoảng, khổ 375 px.
- Kết quả: phần `ca` giữ nguyên 265/265 (chỉ đổi số phiên bản); sheet 264/264; oracle 63/63; engine 265/265 + 1496/1496 ngay lần đầu; store 7/7. Cấy lỗi: lần đầu bắt 3/4, lọt lỗi biên quỹ = 0 (L35) → thêm T28c → 4/4. Trên trình duyệt: T22 33,3% → 41,7%, Vàng → Cam; T24 trụ 2 tháng; mức chung đã lưu vẫn Vàng; mức sốc không lưu.
- Bổ sung: phiên engine cấy 7 lỗi, lọt 2 lỗi sai số số thực → thêm 3 ca L35 (golden 1499 ca thử sốc, oracle 64/64), cấy lại đều bị bắt.
- Kết luận: đạt W08. Bài học lặp lại từ L26: đáp án khớp 100% chưa chứng minh test đủ chặt, phải cấy lỗi mới thấy chỗ hở.

- 14/12: đồng bộ D16 sang Claude Doc (rev 37): hồ sơ + danh mục biến, công thức 9, T22–T29, `thuSoc`, màn 5, W08.

**Tiếp theo:** chốt P20 rồi mới tải template lên Google Sheets; chốt P17 (GitHub Pages); bật chia sẻ "Người xem"; báo cáo một trang mang đi trợ giúp pháp lý (chỉ số liệu, chưa có nhận định pháp lý khi chưa có người duyệt).

# 📅 12/12/2026

**Đã làm:** Tra nguồn ngưỡng (P14), ghi bảng "Căn cứ ngưỡng" vào SPEC. Kết quả: 2 ngưỡng có luật (20%, 100%); DSR Đỏ 50% có chuẩn tham chiếu (trần DSTI ECB, nhưng cho vay nhà); DSR Vàng 30% căn cứ yếu; APR Đỏ 50%, dồn hạn, khoản nhỏ là phán đoán. Không tìm thấy văn bản NHNN về trần DSR cho người vay.

**Phát hiện:** M chỉ gồm nợ tiêu dùng, còn chuẩn quốc tế 30–50% tính cả vay nhà. Quy tắc 20/10 gợi ý nợ tiêu dùng ≤ 10% thu nhập ròng → DSR Vàng 30% có thể quá lỏng với nhóm 18–30 tuổi.

**Quyết định:** chủ dự án chốt mọi ngưỡng là gợi ý chỉnh được, trừ 2 ngưỡng luật (khóa). Mặc định giữ nguyên. Phát hiện: R03 và R04 dùng chung khóa `apr_vang` — R04 phải khóa còn R03 chỉnh được → tách ở 3.0.0.

**D08:** thêm mức Cam giữa Vàng và Đỏ (Vàng nhắc ít, Cam nhắc nhiều). Ngưỡng Cam đề xuất: DSR 40%, APR 35%, dồn hạn 25%, R02 đủ 2 điều kiện. T04 đổi Vàng → Cam. Gộp vào 3.0.0 cùng D07.

**3.0.0 (D07 + D08) — làm theo quy trình D04:**
- Đặc tả: khoảng cho phép (P12, đề xuất), biến mới (`*_cam`, `apr_tran_dan_su` khóa, ngưỡng người dùng).
- `rules.json` 3.0.0: `muc` (4 mức), `khoa`, `khoang`, `thu_tu`, `so_nguyen`; tách `apr_vang` (R03, chỉnh được) khỏi `apr_tran_dan_su` (R04, khóa).
- Test trước: +12 test (Cam từng quy tắc, thứ tự mức, khóa, ngoài khoảng, sai thứ tự, 2 bộ mức) → đỏ → sửa oracle → 37/37.
- Sheet: Hồ sơ có cột Của bạn / Gợi ý / Khoảng / Kiểm tra; Cảnh báo có cột "Theo ngưỡng gợi ý", dòng "Theo ngưỡng gợi ý", nhãn "Đang dùng ngưỡng tự đặt", trạng thái "Kiểm tra lại ngưỡng".
- verify_sheet 234/234 (thêm 12 ca D07/D08, so cả mức gợi ý). Google Sheets thật 4/4 (T04 Cam; T04 tự đặt → Vàng/gợi ý Cam; sửa ngưỡng khóa → Kiểm tra lại ngưỡng; T11).
- Dữ liệu giả lập: Xanh 102 / Vàng 17 / Cam 16 / Đỏ 65 (trước: Vàng 33).

**3.0.1 (D09, P11 câu nhắn):** `messages.json` 16 ô × 3 câu (Vàng/Cam vui có emoji; Đỏ nghiêm túc, không emoji, luôn kèm dòng trợ giúp). Test viết trước (`test_loi_nhan.py`, 12 test: đủ ô, chỗ trống hợp lệ, từ cấm khớp nguyên từ — "nguồn" không bị bắt nhầm "ngu", làm tròn % nửa lên như TEXT()). Sheet thêm cột "Lời nhắn" (câu số 1). Chọn chỗ trống chỉ là % và số đếm để sheet hiển thị giống oracle ở mọi ngôn ngữ máy (dấu thập phân). verify 234/234 (so cả lời nhắn), Google Sheets 2/2 (T04 Cam "39%", T09 Đỏ + trợ giúp).

**Tiếp theo:** chủ dự án thử tay template 3.0.1 (dropdown, đổi ngưỡng, đọc giọng câu nhắn); nhờ người có chuyên môn pháp lý duyệt câu R04; bật chia sẻ "Người xem"; khảo sát đợt 2; đồng bộ Claude Doc với SPEC.

**Đồng bộ Claude Doc với `SPEC.md` (4.0.0):** Claude Doc vẫn là bản 06/12 (8 quy tắc, 3 mức, chưa có D03–D12). Sửa `SPEC.md` trước (còn sót: ngưỡng cũ `nguong_vang/nguong_do` ở Hồ sơ, tên ngưỡng R01, ghi chú "phải tách `apr_vang`" đã làm ở 3.0.0, thiếu ngưỡng R09 trong 2 bảng ngưỡng, "6 chỉ số", trợ giúp chỉ ở R04/R07/R08 thay vì mọi Đỏ, lộ trình thiếu V2.5, T01–T12) → thay từng mục trên Doc: Tổng quan, Mô hình dữ liệu + Danh mục biến (mục mới trên Doc), Công thức (thêm 7. thẻ), Bộ quy tắc (R09, căn cứ ngưỡng, ngưỡng tự đặt, câu nhắn), Đạo đức, Ca kiểm thử T01–T17, Lộ trình (V2.5 theo D02) + Quản trị mô hình D04 (mục mới trên Doc). Đọc lại: không còn "R01–R08", có V2.5. Chưa sửa: sơ đồ flow trên Doc (không kiểm được nội dung hình).

**P08 → D12 (MAJOR 4.0.0): thẻ tín dụng dư nợ + R09.** Chủ dự án chọn 3 phương án đề xuất: nhập tiền lãi sao kê (hệ thống tính lãi thật, giữ D07), thêm R09 "bẫy trả tối thiểu" (trả ≤ lãi → Đỏ; > 24 tháng → Vàng, ngưỡng chỉnh 12–60), sheet riêng "Thẻ tín dụng". Thứ tự: D12 → SPEC (bảng thẻ, biến, công thức 7, R09, T14–T17) → test trước (trượt đúng vì chưa có hàm) → oracle `the_chi_so`, `validate_the` → messages R09 → build.py + verify_sheet (15 ca thẻ). Kết quả: 44/44 + 13/13, verify 249/249; Google Sheets thật: T14 (APR 34,5%, 29 tháng, R09 Vàng, lời nhắn "29 tháng") và T15 (Không trả hết, R09 Đỏ, mức tổng Đỏ) đúng. Lỗi test L24. Template 1BbFv…; file [TEST 4.0.0] T14/T15 trong Drive.

**P15 → D11 (PATCH 3.0.3):** "Kỳ đã trả" = kỳ đã đóng đủ tiền, kỳ đang trễ không tính (cách hiểu không báo thấp rủi ro). Tiêu đề cột J + 1 dòng Hướng dẫn. Test 38/38 + 12/12, verify 234/234; Sheets (1Iozbb…) đọc lại đúng. Đổi tên 10 file khảo sát đợt 2 thành S11–S20 (bỏ họ tên, nghề).

**P10 → D10 (PATCH 3.0.2):** phí một lần (chuyển đổi trả góp, bảo hiểm khoản vay, phí giải ngân) nhập bằng cách trừ vào "số tiền thực nhận" — không thêm biến, công thức không đổi. Sửa SPEC (định nghĩa `so_tien_nhan`, ca T13) → test T13 trước (38/38) → tiêu đề cột E + 2 dòng Hướng dẫn + ví dụ → `rules.json` 3.0.2. Test 38/38 + 12/12, verify 234/234. Tải Sheets (1_rqRui…), đọc lại thấy tiêu đề + hướng dẫn mới.

**Nhận 10 hồ sơ "khảo sát đợt 2":** kiểm trên máy (ẩn danh S11–S20). Tính toán khớp 10/10 (oracle ↔ nhãn file ↔ sheet LibreOffice, kể cả 2 bộ ngưỡng và lời nhắn). Metadata cho thấy file dựng lại bằng công cụ (L22); chủ dự án xác nhận người thật điền → tính vào khảo sát, viết `SURVEY_V2.md` (ẩn danh, chỉ định hướng). Kết quả: 10/10 phân biệt 4 mức; 2/10 sửa ngưỡng (DSR), trong khoảng → giữ P12; lời nhắn không ai thấy phiền/sến; P10 lặp lại → ưu tiên. Thêm P15, P16. Ý đáng giữ nếu được xác nhận (đánh dấu "chưa xác nhận"): kỳ trả theo tuần/10 ngày (app vay nóng) — **mới, chưa có P**; ví trả sau trả 1 lần kỳ sau; phí tất toán trước hạn; dư nợ thẻ trả tối thiểu (P08); vay trả gốc cuối kỳ (P07); phí phạt trễ hạn (P09); "kỳ đã trả" khi đang trễ hiểu thế nào; thu nhập không cố định ngày (bán online).

**Chuẩn bị khảo sát đợt 2:** sheet Góp ý 5 → 7 câu (thêm: phân biệt Vàng/Cam/Đỏ; ngưỡng tự sửa — dữ liệu cho P12; giọng lời nhắn; ví dụ khoản chưa có chỗ nhập theo P07–P09). Không đổi quy tắc → giữ 3.0.1. Test 37/37 + 12/12, verify 234/234; tải lại Sheets (1WreDIL…), đọc lại đủ 7 câu. Dọn CLAUDE.md: bảng 8 quy tắc thêm Cam, bỏ ghi chú `<=` đã cũ, danh mục trỏ về `rules.json`, đánh dấu D01 xong.: tách `apr_vang`, khóa ngưỡng luật, cột mức theo ngưỡng gợi ý.

# 📅 11/12/2026

**Đã làm**
- Nạp bối cảnh: `CLAUDE.md`, `SPEC.md` (bản xuất offline từ Claude Doc).
- Rà toàn bộ `build.py`, `gen.py` → 14 lỗi (L01–L14).
- Phản biện "tìm dữ liệu thật trước" → D01: sửa logic trước.
- Phân tích hành vi khai báo của người dùng: sai số nghiêng về phía báo thấp rủi ro → P04 (chờ chốt).
- Phản biện "AI cố vấn" → D02: engine tất định ở V2, LLM chỉ giải thích ở V2.5.
- Chốt T11, R07, R01 → D03.
- Áp dụng quản trị mô hình → D04: `rules.json`, phiên bản 1.0.0, `ISSUES.md`.
- Đặc tả thêm danh mục biến và quy tắc mở rộng.

**Thí nghiệm**

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E01 | `gen.py` tái lập được với seed 42 | Sinh lại `data.xlsx`, so từng ô với bản cũ | 4/4 sheet khớp | Dữ liệu giả lập tái lập được |
| E02 | Oracle tính APR đúng như đặc tả | Chạy `irr_apr` cho T03–T06, T12 | T03 62,81%; T04 39,18%; T05 34,17%; T06 0%; T12 không lỗi | Oracle đúng ở các ca chuẩn |
| E03 | Hàm RATE của sheet hội tụ với mọi khoản giả lập | Mô phỏng RATE kiểu Excel (guess 10%, 20 vòng Newton) trên 256 khoản | 0 khoản không hội tụ, kể cả APR 671% | Chưa thấy rủi ro `#NUM!`; chưa kiểm trên Google Sheets thật |
| E04 | Dữ liệu giả lập có vi phạm T11 | Đếm `n×pay < P` | 47/256 khoản vi phạm | Lỗi L04 |
| E05 | Đưa ngưỡng ra `rules.json` không làm đổi kết quả | Sinh lại sheet và dữ liệu, so từng ô với bản trước khi sửa | Dữ liệu + đáp án không đổi (Xanh 102 / Vàng 33 / Đỏ 65); sheet chỉ đổi đúng 46 ô dự kiến | Tái cấu trúc an toàn (L13 đã sửa) |

**Đã làm (chiều) — test + sửa 🔴 L01–L04**
- Tách oracle ra `oracle.py` (`validate`, `irr_apr`, `chi_phi_vay`, `evaluate`); `gen.py` gọi oracle thay vì tính tại chỗ.
- `cases.py`: đầu vào ca chuẩn dùng chung cho `build.py --test` và `test_oracle.py` (đã kiểm khớp từng dòng với dữ liệu cũ trong `build.py`).
- `test_oracle.py`: 18 test = T01–T12 + 6 ca biên. 18/18 đạt.
- Sửa L01, L02, L03 trong sheet; L03 trong oracle; L04 trong `gen.py`.

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E06 | Bộ test bắt được lỗi thật (không phải test luôn đạt) | Cấy 5 lỗi vào oracle: bỏ chặn T11, DSR vàng 35%, vô hiệu R04 Đỏ, dồn hạn 3 ngày, khoản nhỏ 300k | 5/5 bị bắt (lần đầu cấy R04 sai cách, APR ca test ~2.600% vẫn vượt ngưỡng 500%; cấy lại thì bắt được) | Test có sức bắt lỗi |
| E07 | Tách oracle ra module không đổi kết quả | Chạy `evaluate` trên `data.xlsx` cũ, so với sheet "Đáp án" | 160/160 khớp; 40 người bị chặn vì có khoản vi phạm T11 | Tái cấu trúc tương đương; xác nhận L04 ảnh hưởng 40 người |
| E08 | Sửa L04 không làm đổi phân bố cảnh báo | Sinh lại seed 42, so với bản trước | 0 vi phạm T11; 97/256 khoản đổi số tiền nhận (khoản lãi 0%); 0 người đổi mức tổng | Đáp án đối chiếu sheet cũ không còn khớp từng ô (số tiền nhận đổi) → phải đối chiếu lại |

**Đã làm (tối) — kiểm sheet bằng tính toán thật**
- Cài LibreOffice 26.8.3. Viết `verify_sheet.py`: nạp dữ liệu vào `ews.xlsx`, LibreOffice tính lại, so mức tổng + từng quy tắc + 5 chỉ số với oracle.
- Oracle `validate` kiểm thêm trường bắt buộc (loại, bên cho vay, mục đích, ngày đến hạn); thiếu tên vẫn tính. Thêm 1 test → 19/19 đạt.

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E09 | Sheet mới khớp oracle trên mọi ca | `verify_sheet.py`: 11 ca chuẩn + 5 ca biên + 200 người giả lập = 216 ca | 216/216 khớp (45 giây) | L01–L03 sửa đúng trên sheet; L09 đóng |
| E10 | Bộ đối chiếu bắt được lỗi (không phải luôn khớp) | Chạy `verify_sheet.py` với sheet trước khi sửa | 212/216; lệch đúng 4 ca: T11 → Xanh, thiếu tên → Xanh (M = 0), thu nhập trống → Xanh, thiếu ngày đến hạn → Vàng | Xác nhận lỗi cũ làm sheet báo nhẹ hơn thực tế; bộ đối chiếu có sức bắt lỗi |

- Tải `ews.xlsx` lên Google Drive thành Google Sheets mới (không có connector Sheets để sửa file cũ tại chỗ). Đọc lại: đủ 5 sheet, công thức chạy trên Sheets; sheet trống hiện "Chưa nhập thu nhập" đúng. File cũ giữ nguyên, ghi "KHÔNG gửi nữa" trong `CLAUDE.md`.

**Đã làm (tối) — kiểm 5 hồ sơ trong zip**

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E11 | 5 hồ sơ là dữ liệu khảo sát nhập trên template hiện hành, cho đúng mức ghi trên tên file | Giải nén riêng; đọc công thức; LibreOffice tính lại; oracle; so với `ews.xlsx` | File tạo bằng openpyxl, không có giá trị tính sẵn; dùng biến thể template khác 233 ô, danh mục mới, APR danh nghĩa, R03 `#VALUE!` ở cả 5. Mức theo tên file / sheet biến thể / oracle: (1) Xanh/Xanh/Xanh; (2) Vàng/Vàng/**Đỏ**; (3) Vàng/Vàng/Vàng; (4) Đỏ/Đỏ/Đỏ; (5) Đỏ/Đỏ/Đỏ | Không phải dữ liệu khảo sát thật từ template hiện hành → không tính vào khảo sát. Lộ thêm L15–L19, trong đó L18 là lỗi thật của oracle/template hiện hành |

**Nguồn (xác nhận):** người thật nhập trên Google Sheets, sau đó dùng **công cụ AI khác gom thành file** → AI tự đổi danh mục và công thức. Chưa biết AI có đổi cả số liệu đầu vào / góp ý không: cần bản gốc để đối chiếu (E12).

Góp ý trong 5 file nêu các nhánh nghiệp vụ chưa có chỗ nhập: kỳ trả theo tuần/14 ngày; vay chỉ trả lãi, gốc cuối kỳ; dư nợ thẻ xoay vòng; phí phạt trễ hạn; phí trừ thẳng vào tiền giải ngân (khớp P04). Ghi làm ứng viên P05–P09, chưa chốt.

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E12 | Bộ 10 "bản sao" là dữ liệu gốc, dùng để đối chiếu với 5 hồ sơ AI gom | Đọc 50 CSV; oracle; so số liệu các cặp hồ sơ giống nhau; so câu góp ý bằng difflib; kiểm góp ý ↔ kết quả | Cột tự tính khớp oracle 10/10 (APR thật). Nhưng: định dạng pandas, không phải xuất từ Sheets; số liệu cùng "người" khác nhau giữa 2 bộ; góp ý trùng tới 100%; 1 góp ý mâu thuẫn với chính kết quả; 1 nhãn tên file sai (Vàng → thực tế Đỏ) | Không phải bản gốc của người thật → không đối chiếu được độ chính xác AI gom; không dùng làm dữ liệu khảo sát (L20) |

**Khảo sát V0 (D05):** chủ dự án xác nhận bộ 10 hồ sơ là người thật → phân tích trong `SURVEY_V0.md`. Phát hiện chính: S09 mất R07 do L18 (lỗi xảy ra trên dữ liệu thật, không chỉ lý thuyết); 3/10 người gặp phí một lần → P10.

| Mã | Giả thuyết | Cách làm | Kết quả | Kết luận |
| --- | --- | --- | --- | --- |
| E13 | Sửa L18 theo D06 không đổi kết quả dữ liệu cũ, chỉ sửa ca có giá trị lạ | Test trước (6 test mới trượt) → rules.json 2.0.0, oracle, build.py → 25/25 test; `verify_sheet.py` thêm 6 ca; chạy lại `data.xlsx` và 10 hồ sơ khảo sát | 25/25 test; sheet khớp oracle 222/222; `data.xlsx` giữ Xanh 102 / Vàng 33 / Đỏ 65. Khảo sát: S09 thêm R07 Đỏ; S07, S08 hết R04 Vàng sai (vay ngân hàng giờ thuộc nhóm TCTD); mức tổng 10 hồ sơ không đổi. Phát hiện thêm: MATCH của sheet không phân biệt hoa/thường ("có" lọt) → đổi sang EXACT | Sửa đúng phạm vi. Bài học: oracle và sheet phải có cùng ngữ nghĩa so chuỗi, không chỉ cùng danh sách |

**Tiếp theo**
- Làm D07 (3.0.0): khóa ngưỡng luật, khoảng sửa (P12), cột mức theo ngưỡng gợi ý — sau khi tra nguồn P14.
- Sửa sheet tại chỗ cần phiên mới có connector Google Sheets.
- ~~Sửa L18~~ (xong, E13)
- ~~Tải `ews.xlsx` 2.0.0 lên Google Sheets~~ (xong 11/12; bản đầu `1GKt9s7…` dính L21, thay bằng `1uhMlFt…`; đọc lại qua Drive: đủ 5 sheet, in 2.0.0, sheet trống ra Xanh/"Chưa nhập thu nhập")
- ~~Thử trên Google Sheets~~ — lần 1 (tay): T01 bị chặn nhầm → L21, sửa bằng SUMPRODUCT. Lần 2 (tải 3 file `[TEST L21]` có sẵn dữ liệu, đọc giá trị Sheets tự tính qua Drive): T01, T11, "có" thường — 3/3 đạt. Cách này lặp lại được cho mỗi lần tải template.
- Bật chia sẻ "Người xem" cho template mới trước khi gửi link `/copy`.
- Đồng bộ Claude Doc với `SPEC.md` (D03, D04, V2.5, danh mục biến); vẽ lại sơ đồ flow sản phẩm.
