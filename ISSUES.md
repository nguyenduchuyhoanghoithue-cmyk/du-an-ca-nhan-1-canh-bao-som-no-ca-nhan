# Nhật ký lỗi

Mỗi lỗi: mã, mức độ, mô tả, cách phát hiện, trạng thái, cách sửa. Mức độ: 🔴 **Cao** = có thể báo Xanh sai cho người có rủi ro; 🟡 **TB** = lỗ hổng kiểm thử / lệch đặc tả; ⚪ **Thấp** = tiện dụng.

Mỗi đợt phát hiện lỗi là một mục ngày (mới nhất ở trên). Khi sửa xong một lỗi, ghi ngày sửa vào cột "Trạng thái".

---

# 📅 13/12/2026 — Đợt 6: engine V1 viết độc lập từ SPEC (E15)

**Cách kiểm:** viết `web/engine.js` chỉ từ `SPEC.md`, `rules.json`, `messages.json`, hợp đồng `web/test_engine.mjs` (không mở oracle/sheet code), chạy với `golden.json`. Lần chạy đầu 249/250; sau L25 250/250. Sau đó cấy 15 lỗi vào engine để xem golden bắt được không (L26).

| Mã | Mức | Mô tả | Phát hiện bằng | Trạng thái | Cách sửa / ghi chú |
|---|---|---|---|---|---|
| L25 | 🟡 TB | **SPEC thiếu định nghĩa `so_thang` tổng trong `danhGia` khi có thẻ không bao giờ trả hết (∞).** SPEC chỉ định nghĩa `so_thang` từng thẻ (∞ khi trả ≤ lãi) và R09 dùng "số tháng trả hết lâu nhất". Engine lấy max → ∞; golden ghi **0** (T15), trong khi `the_chi_so` của cùng ca ghi `null` = ∞ → hai quy ước cho cùng một đại lượng. Mức không đổi (R09 Đỏ), nhưng app hiển thị `so_thang` tổng sẽ ra "0 tháng" cho người không bao giờ trả hết | Engine V1 viết độc lập từ SPEC lệch golden (T15 · so_thang) | Đã sửa 13/12 | Engine tạm theo golden: max các thẻ trả hết được, 0 nếu không có (golden không phân biệt với "∞ → 0"). Cần chốt trong SPEC: ∞ biểu diễn thế nào ở `ket_qua` (đề xuất `null` như `the_chi_so`), và có ca 2 thẻ (một ∞, một > 24 tháng). Giao diện lấy số tháng từng thẻ qua `theChiSo`, không dùng `so_thang` tổng **Đã sửa:** SPEC công thức 7 + `danhGia`: `so_thang` = ∞ (`null` trong JSON) khi có thẻ trả ≤ lãi; oracle sửa theo (test T15 đổi kỳ vọng 0 → ∞, thêm ca 2 thẻ); engine trả `Infinity`. |
| L26 | 🟡 TB | **Golden không khóa các biên so sánh:** 4/15 lỗi cấy vẫn 250/250: (1) R04 Vàng `>` 20% đổi thành `≥`; (2) R02 tổng còn phải trả `≥` thu nhập đổi thành `>`; (3) R09 Vàng `>` 24 tháng đổi thành `≥`; (4) làm tròn % nửa lên đổi thành nửa xuống. SPEC ghi rõ cả 4 nhưng không ca nào nằm đúng biên → engine/oracle/sheet có thể lệch ở biên mà không bị bắt. Bị bắt (11/15): R01/R03/R05 `≥`→`>`, dồn hạn tính cả d = 0, khoản nhỏ `<`→`≤`, R09 Đỏ `≤`→`<`, R07/R08 tính cả khoản đã xong, khoản đã xong vẫn tính, `so_khoan_mo` bỏ thẻ, nối trợ giúp sai ký tự | Cấy lỗi vào engine V1, chạy `web/test_engine.mjs` | Đã sửa 13/12 (trừ R04) | Thêm ca biên vào bộ `cases.doi_chieu()`: APR ngoài TCTD đúng 20% (R04 Xanh); tổng khoản nhỏ còn trả đúng 1 tháng thu nhập (R02 Vàng); thẻ đúng 24 tháng (R09 Xanh); DSR/APR có % lẻ đúng ,5 (vd 32,5% → "33%"). Sinh lại golden **Đã sửa:** thêm 6 ca vào `cases.BIEN` → golden 256 ca; 3/4 bản cài lỗi giờ trượt (R02, R09, làm tròn). **Còn lại R04 `>` 20%:** APR giải bằng IRR nên số tiền nguyên không cho APR đúng 20,000…%, ngưỡng khóa theo luật nên không hạ được → không kiểm được bằng dữ liệu; rủi ro thực tế không đáng kể (chỉ lệch khi APR trùng đúng 20%). Chấp nhận, ghi rõ ở đây. **Bổ sung 13/12 (phân tích giá trị biên, ISO/IEC/IEEE 29119-4:2021 mục 5.2.3, kiểu 2 giá trị của ISTQB):** khi không tạo được giá trị đúng biên thì kiểm 2 giá trị kề biên gần nhất để khóa vị trí biên. Hai ca (thu nhập 15tr, lương ngày 10, một khoản `Vay người quen` / `Cá nhân`, nhận 1.000.000, 6 kỳ, hạn ngày 20, `Sinh hoạt`): **(a)** 6 × 175.710 → APR ≈ 19,9994% → R03 Xanh, R04 Xanh, mức tổng Xanh; **(b)** 6 × 175.711 → APR ≈ 20,0018% → R03 Vàng, R04 Vàng, mức tổng Vàng. Hai ca chỉ cách nhau 1 đồng/kỳ, là cặp kề biên hẹp nhất với số tiền nguyên (dò tiền mỗi kỳ từ 166.667 đến 200.000 bằng engine V1). Hai ca khóa được biên 20% của cả R03 lẫn R04 (bắt lỗi kiểu dùng `apr_vang` thay `apr_tran_dan_su`, hoặc lệch biên ≥ 0,002 điểm %), nhưng **không** phân biệt được `>` với `≥`: phần đó vẫn là giới hạn đã biết. Đã thêm 13/12 vào `cases.BIEN` + test oracle `test_L26_ke_bien_R04` (oracle tự tính ra cùng APR 0,19999416 / 0,20001787); golden 258/258, sheet 257/257. |
| L27 | ⚪ Thấp | **SPEC mâu thuẫn D12 về thẻ trong R02:** công thức 7 ghi "số khoản đang trả và tổng còn phải trả (+ dư nợ) tính cả thẻ" — đọc được là thẻ vào R02; D12 ghi "Không vào R02". Engine theo D12 (thẻ không tính là khoản nhỏ) và khớp golden. Ngoài ra "tổng còn phải trả (+ dư nợ)" không là đầu ra nào của `danhGia` | Engine V1 viết độc lập từ SPEC, đọc đối chiếu D12 | Đã sửa 13/12 | Sửa câu SPEC: "số khoản đang mở (`so_khoan_mo`) tính cả thẻ; R02 không tính thẻ (D12)". Cân nhắc ca có thẻ trả < 1 triệu/tháng + 4 khoản nhỏ để khóa hành vi **Đã sửa:** câu SPEC công thức 7 viết lại: `so_khoan_mo` tính cả thẻ; thẻ không vào R02, R04, R07 (D12); thêm ca 4 khoản nhỏ + thẻ trả 500k (R02 Xanh). |
| L28 | ⚪ Thấp | **Lỗi ở test, không ở engine:** `web/test_engine.mjs` (Claude phiên chính viết) quy đổi ∞ → `null` cho `the_chi_so` nhưng quên ở `ket_qua.so_thang` → engine đúng SPEC (`Infinity`) vẫn bị báo lệch, thông báo lại in `engine null, đáp án null` (vì `JSON.stringify(Infinity)` = `null`) | Phiên engine độc lập phát hiện khi sửa L25: chạy bản test vá một dòng thì 256/256 | Đã sửa 13/12 | Quy đổi ∞ → `null` trước khi so. Bài học: test cũng là code, cũng cần được người khác kiểm |
| L29 | 🔴 Cao | **Lệnh chạy app trong SPEC/D13 (`python -m http.server`) mở cả thư mục gốc ra mạng LAN** (mặc định bind 0.0.0.0) — thư mục gốc trên máy có dữ liệu khảo sát gốc và file zip (chỉ bị `.gitignore` chặn khỏi GitHub, không chặn khỏi máy chủ). Lần chạy đầu để kiểm giao diện đã mở ~1 phút trước khi phát hiện | Claude thấy danh sách thư mục ở `http://localhost:8000/` khi mở máy chủ xem thử | Đã sửa 13/12 | `--bind 127.0.0.1` trong `.claude/launch.json`, SPEC, CLAUDE.md và thông báo lỗi của app. Bài học: `.gitignore` chỉ bảo vệ khi đẩy lên mạng, không bảo vệ khi chạy máy chủ tại chỗ |
| L30 | 🟡 TB | **Ô nhập của form không có tên với trình đọc màn hình:** nhãn bọc ngoài ô cùng dòng gợi ý, cây trợ năng hiện `textbox` không tên (trái yêu cầu "mỗi ô có nhãn" của SPEC V1) | Kiểm giao diện bằng cây trợ năng (read_page) | Đã sửa 13/12 | Gắn nhãn bằng `for`/`id`, gợi ý bằng `aria-describedby` |
| L31 | ⚪ Thấp | **Báo lỗi ngưỡng dùng tên biến và số thập phân** ("Ngưỡng dsr_vang ngoài khoảng 0.1–0.4"); ô bị trả về giá trị cũ, mất số vừa gõ | Thử W04 trên trình duyệt | Đã sửa 13/12 | App dịch tên biến sang nhãn, khoảng sang %; giữ bản nháp khi báo lỗi. Engine không đổi |
| L32 | ⚪ Thấp | **Khổ điện thoại: hai huy hiệu mức "Của bạn" và "Gợi ý" mất tiêu đề cột**; huy hiệu gợi ý ở khối tổng to bằng mức chung | Ảnh chụp 375 px (W07) | Đã sửa 13/12 | Nhãn nhỏ trên mỗi huy hiệu khi màn hẹp; chỉ mức chung cỡ lớn |
| L33 | 🟡 TB | **Nhập khoản xong không thấy cảnh báo:** mức chỉ hiện ở màn Tổng quan; lưu khoản xong app ở lại danh sách, không báo gì; trên màn rộng thanh tab dưới đáy dễ bỏ qua → người dùng tưởng app không cảnh báo | Chủ dự án thử tay (khoản lãi thật 281,6%/năm, "nó không ra cảnh báo gì") | Đã sửa 13/12 | Dải trạng thái đầu mọi màn: mức chung + tỷ lệ trả nợ + nút "Xem chi tiết"; chưa có hồ sơ thì nút "Nhập hồ sơ". Bài học: Claude tự thử (E17) biết trước cảnh báo nằm ở đâu nên không thấy lỗi này — cần người dùng thật thử |
| L34 | 🔴 Cao | **Mô hình chỉ hiểu trả đều:** khoản "mỗi tháng trả lãi, cuối kỳ trả gốc" bị tính như trả góp đều → APR thấp (281,6% thay vì 493,6%/năm), tháng trả gốc không vào DSR → **báo thấp rủi ro** | Chủ dự án hỏi "800k trả theo tháng là trả lãi hay trả gốc" khi thử app với khoản thật | Đã sửa 13/12 | D15, quy tắc 5.0.0: biến `kieu_tra`, công thức 8, T18–T21. Còn giản lược "vay 10 nhận 8" → P19. Bài học: đặc tả viết từ góc nhìn trả góp/BNPL, chưa hỏi người dùng các kiểu vay ngoài |

---

# 📅 12/12/2026 — Đợt 5: làm P08 (thẻ tín dụng, 4.0.0)

| Mã | Mức | Mô tả | Phát hiện bằng | Trạng thái | Cách sửa / ghi chú |
|---|---|---|---|---|---|
| L24 | ⚪ Thấp | **AI viết sai kỳ vọng test T16**: thẻ trả 5tr/tháng trên thu nhập 15tr, test ghi mức tổng Xanh, quên DSR 33% → R01 Vàng. Oracle đúng, test sai | Chạy test trước khi viết sheet (43/44 trượt T16), đọc lại kết quả oracle | Đã sửa 12/12/2026 | Sửa kỳ vọng (R01 Vàng) + câu chữ T16 trong SPEC. Bài học: test viết trước cũng phải tự kiểm chéo mọi quy tắc, không chỉ quy tắc đang thêm |

---

# 📅 12/12/2026 — Đợt 4: kiểm 10 hồ sơ "khảo sát đợt 2" (`KhaoSat_Dot2_CanhBaoSomNoCaNhan_10_HoSo/`)

**Cách kiểm:** đọc dữ liệu + công thức + metadata trên máy (không tải đi đâu), chạy oracle với ngưỡng người dùng, tính lại bằng LibreOffice, so mức trên tên file. Ẩn danh S11–S20 theo thứ tự thư mục.

**Kết quả tính:** oracle khớp nhãn mức trên tên file 10/10; sheet (LibreOffice) khớp oracle 10/10 ở mức tổng, mức gợi ý, 7 quy tắc × 2 bộ ngưỡng và lời nhắn (sau khi khôi phục tiền tố `_xlfn.` cho MAXIFS, xem L23). Phân bố: Xanh 2 / Vàng 3 / Cam 2 / Đỏ 3. S20 tự nới DSR lên 35/45/55% → R01 "của bạn" Xanh nhưng "gợi ý" Vàng (cơ chế chống tự tắt D07 hoạt động).

| Mã | Mức | Mô tả | Phát hiện bằng | Trạng thái | Cách sửa / ghi chú |
|---|---|---|---|---|---|
| L22 | 🔴 Cao | **Bộ 10 hồ sơ đợt 2 có dấu hiệu do chương trình tạo, không phải người thật điền:** (1) cả 10 file sửa lần cuối trong 3 giây (14:04:19–14:04:22 UTC), chỉ ~11 phút sau khi tải template (13:53 UTC); (2) không có giá trị tính sẵn ở mọi ô công thức → chưa từng được mở/tính trên Google Sheets hay Excel; `AppVersion 3.1` là dấu của openpyxl, không phải Excel thật; (3) tên file ghi sẵn mức + mã quy tắc, mỗi file "phủ" đúng một quy tắc (R01…R08, sửa ngưỡng) như bộ ca kiểm thử; (4) 0 lỗi nhập, mọi giá trị đúng danh mục (đợt V0: 9/10 có giá trị lạ); (5) góp ý nhắc số liệu chỉ thấy được sau khi sheet tính (vd "lãi 12–19%/năm", "R07 bật cờ Đỏ") dù file chưa từng được tính; (6) tên file chứa họ tên đầy đủ (đã đổi thành S11–S20, 12/12/2026) | Metadata file, so giá trị tính sẵn, đối chiếu L20 | Đóng 12/12/2026 — chủ dự án xác nhận người thật điền (như D05) | Tính vào khảo sát → `SURVEY_V2.md`, kèm ghi chú dấu hiệu này; chỉ dùng định hướng, không hiệu chỉnh ngưỡng. Dùng được làm bộ kiểm thử **giả lập** (10/10 khớp). Khảo sát thật: người tham gia gửi ảnh chụp sheet "Cảnh báo" + "Góp ý" hoặc file tải trực tiếp từ Google Sheets (có giá trị tính sẵn), không qua công cụ AI |
| L23 | ⚪ Thấp | File đợt 2 ghi `MAXIFS` không có tiền tố `_xlfn.` → LibreOffice báo `#NAME?` ở R03 (Google Sheets vẫn hiểu). Template gốc `ews.xlsx` đúng; lỗi do công cụ dựng lại file | `verify` lần 1: 0/10 khớp, lệch đúng dòng R03 | Không cần sửa template | Thêm dấu hiệu file không phải bản tải từ template gốc (củng cố L22) |

---

# 📅 11/12/2026 — Đợt 3: thử template 2.0.0 trên Google Sheets

| Mã | Mức | Mô tả | Phát hiện bằng | Trạng thái | Cách sửa / ghi chú |
|---|---|---|---|---|---|
| L21 | 🔴 Cao | **Google Sheets chặn nhầm mọi dòng hợp lệ** (T01 ra "Kiểm tra lại dữ liệu", mọi chỉ số = 0). Kiểm danh mục viết `OR(EXACT(B5,{"…","…"}))` (AI viết khi sửa L18): Google Sheets không tự mở rộng mảng trong công thức thường → chỉ so với phần tử đầu danh sách. LibreOffice mở rộng mảng nên `verify_sheet.py` vẫn 222/222 → kiểm bằng LibreOffice **không thay** được thử trên Sheets | Chủ dự án nhập T01 bằng tay trên bản sao Google Sheets | Đã sửa 11/12/2026 | Đổi thành `SUMPRODUCT(--EXACT(…))>0` (ép tính mảng ở Excel/LibreOffice/Sheets). Không đổi logic → giữ phiên bản 2.0.0. 25/25 test, verify 222/222. Tải file mới (ID `1uhMlFt…`); file `1GKt9s7…` đổi tên "[LỖI L21 – KHÔNG GỬI]". Kiểm lại trên Google Sheets (tải 3 file có sẵn dữ liệu qua Drive, đọc giá trị Sheets tự tính): T01 Vàng 33,3% / 5.000.000; T11 Sai số liệu → Kiểm tra lại dữ liệu; "có" thường → Sai số liệu → Kiểm tra lại dữ liệu — 3/3 đạt |

---

# 📅 11/12/2026 — Đợt 2: kiểm 5 hồ sơ trong `Canh_Bao_Som_No_Ca_Nhan_5_Ho_So.zip`

**Cách kiểm:** giải nén riêng (scratchpad), đọc dữ liệu + công thức, tính lại bằng LibreOffice, chạy oracle, so với mức ghi trên tên file, so công thức với `ews.xlsx` hiện hành.

**Bối cảnh:** dữ liệu của 5 người thật, **được gom bằng một công cụ AI khác** (xác nhận 11/12/2026). AI đó dựng lại file bằng openpyxl (không có giá trị tính sẵn) trên một **biến thể template do nó tự sửa, chưa được duyệt**: 233 ô công thức khác `ews.xlsx`, danh mục mới (Ngân hàng, Ví điện tử / BNPL, Vay ngân hàng, Học tập / Công việc, Y tế / Khẩn cấp, Kinh doanh nhỏ, Trả nợ khoản khác…) nhưng vẫn ghi "phiên bản 1.0.0".

| Mã | Mức | Mô tả | Phát hiện bằng | Trạng thái | Cách sửa / ghi chú |
|---|---|---|---|---|---|
| L15 | 🔴 Cao | **Lỗi do AI gom dữ liệu:** tự tạo biến thể template ngoài quy trình D04: đổi công thức + danh mục mà không qua đặc tả/quyết định, vẫn ghi phiên bản 1.0.0 → không truy vết được | So từng ô với `ews.xlsx` | Mở | Không dùng biến thể. Danh mục mới (nếu muốn) phải qua P05 → đặc tả → `rules.json` → tăng phiên bản |
| L16 | 🔴 Cao | Biến thể: APR = `RATE×12` (lãi danh nghĩa) thay vì `(1+r)^12−1` (lãi thật) → APR thấp hơn thực tế, trái đặc tả (T03 sẽ ra ~49% thay vì 62,8%) | Đọc công thức cột O | Mở (chỉ ở biến thể) | Template hiện hành đúng |
| L17 | 🔴 Cao | Biến thể: ô "Lãi suất thật cao nhất" dùng `SUMPRODUCT(MAX(...))` → `#VALUE!` ở cả 5 file → R03 lỗi, mức tổng bỏ qua R03. Hồ sơ 2: sheet ra Vàng, đúng phải là Đỏ (Kredivo APR thật 50,6%) | LibreOffice tính lại | Mở (chỉ ở biến thể) | Template hiện hành dùng `MAXIFS` |
| L18 | 🔴 Cao | **Oracle + template hiện hành so khớp danh mục bằng chuỗi chính xác**: giá trị lạ đi qua im lặng. "Trả nợ khoản khác" ≠ "Trả khoản khác" → R07 Xanh (hồ sơ 5 bị bỏ sót R07); "Ngân hàng" ≠ TCTD → R04 Vàng sai cho vay ngân hàng 22,8% (hồ sơ 3) | Chạy oracle trên 5 hồ sơ | **Đã sửa 11/12/2026** (D06, quy tắc 2.0.0): oracle + sheet chặn giá trị ngoài danh mục (sheet dùng EXACT, phân biệt hoa/thường như oracle); quy tắc dùng nhóm trong `rules.json`; đồng nghĩa chỉ qua `oracle.normalize`. Kiểm: 25/25 test, `verify_sheet.py` 222/222, S09 ra R07 Đỏ | Oracle `validate` chặn giá trị ngoài danh mục (danh mục đặt trong `rules.json`); đúng quy tắc mở rộng số 4 trong đặc tả |
| L20 | 🔴 Cao | **Dữ liệu "khảo sát" có dấu hiệu do AI tạo, không phải câu trả lời thật** (bộ 10 CSV `…_10_Ho_So_Ban_Sao.zip`): (1) CSV ghi số kiểu pandas `1.5e+07`, mất tiêu đề và ô MỨC TỔNG → không phải file xuất từ Google Sheets; (2) cùng một "người" có số liệu khác nhau giữa 2 bộ (Kredivo 2,8tr/525k ↔ 2,7tr/510k; TPBank 80tr ↔ 75tr; Home Credit 4,5tr ↔ 4,2tr); (3) góp ý trùng 83–100% câu chữ với bộ 5 hồ sơ; (4) Bản sao 09 góp ý khen R07 nhưng chính sheet ghi R07 Xanh; (5) Bản sao 03 tên ghi "Mức Vàng" nhưng R03 Đỏ (Kredivo 54,6%) → mức tổng Đỏ | So từng hồ sơ: oracle, độ giống câu chữ (difflib), so số liệu giữa 2 bộ | Mở | Không tính vào khảo sát. Có thể dùng làm bộ kiểm thử **giả lập** (ghi rõ "giả lập") sau khi chuẩn hóa danh mục. Thu khảo sát thật bằng file/ảnh gốc, gom bằng script, không qua AI |
| L19 | 🟡 TB | Biến thể: còn lỗi cũ L01 (điều kiện dòng trống theo cột E), L03 (`<=` → APR 0), L02 (không chặn thu nhập trống) | Đọc công thức | Mở (chỉ ở biến thể) | Template hiện hành đã sửa |

---

# 📅 11/12/2026 — Đợt rà toàn bộ code

**Cách rà:** đọc toàn bộ `build.py`, `gen.py`, `SPEC.md`; sinh lại dữ liệu seed 42; kiểm oracle bằng Python; mô phỏng RATE kiểu Excel (guess 10%, 20 vòng). Chưa tính lại sheet bằng LibreOffice (máy không có).

| Mã | Mức | Mô tả | Phát hiện bằng | Trạng thái | Cách sửa / ghi chú |
|---|---|---|---|---|---|
| L01 | 🔴 Cao | Dòng không có "Tên khoản" bị bỏ qua hoàn toàn (mọi công thức có điều kiện `$D{r}=""`) → khoản đó không được tính, có thể ra Xanh sai | Đọc công thức `build.py` | **Đã sửa + kiểm 11/12/2026** (`verify_sheet.py`) | Dòng trống = `COUNTA(B:K)=0`; thiếu tên vẫn tính; thiếu trường bắt buộc → cột Mức "Thiếu dữ liệu", mức tổng "Kiểm tra lại dữ liệu" |
| L02 | 🔴 Cao | Thu nhập để trống → DSR = 0 → Xanh. Validation chỉ chặn ≤ 0 khi có nhập | Đọc công thức `build.py` | **Đã sửa + kiểm 11/12/2026** (`verify_sheet.py`) | Mức tổng "Chưa nhập thu nhập" khi thu nhập trống/≤ 0; oracle `validate` ném lỗi (test T11) |
| L03 | 🔴 Cao | T11 chưa chặn: `n×pay < P` vẫn cho APR 0 (`build.py` công thức cột O, `gen.py` `irr_apr`) | Đối chiếu `SPEC.md` T11 | **Đã sửa + kiểm 11/12/2026** (oracle có test; sheet kiểm bằng `verify_sheet.py`) | Oracle: `validate` + `irr_apr` ném lỗi khi `<`, `=` → APR 0. Sheet: cột Mức "Sai số liệu", dòng bị loại khỏi tổng, mức tổng "Kiểm tra lại dữ liệu" |
| L04 | 🔴 Cao | 47/256 khoản giả lập vi phạm T11 do `r1000` làm tròn tiền mỗi kỳ xuống | Script đếm `n*pay<P` | **Đã sửa 11/12/2026** | Lãi 0% thì `P = n × pay`. Còn 0 vi phạm; 97/256 khoản đổi số tiền nhận, không ai đổi mức tổng (Xanh 102 / Vàng 33 / Đỏ 65) |
| L05 | 🟡 TB | Không có khoản đã trả xong (`ky_da_tra` trong `0..n-1`) → nhánh "Xong" và lọc `L>0` chưa được kiểm | Đọc `gen.py` + script đếm | Mở (oracle đã có test khoản đã xong) | Dữ liệu giả lập vẫn chưa có khoản đã xong |
| L06 | 🟡 TB | Ngày đến hạn chỉ 1–28 → biên tháng chưa kiểm. Lương ngày 1, hạn ngày 31: `MOD(-30,30)=0` → R05 không bật | Đọc `gen.py` + tính tay | Mở | Thêm ca biên; cân nhắc cách tính khoảng cách ngày thật ở V1 |
| L07 | 🟡 TB | Không sinh loại "Khác", thu nhập không bao giờ = 0 | Script đếm | Mở | Thêm ca biên |
| L08 | 🟡 TB | Không có test tự động: `--test` chỉ nạp dữ liệu, không kiểm kết quả; cả dự án chỉ 1 `assert` (T03) | Đọc code | **Đã sửa 11/12/2026** | `test_oracle.py`: 19 test (T01–T12 + 7 ca biên), cấy lỗi 5/5 bị bắt. Sheet: `verify_sheet.py` (xem L09) |
| L09 | 🟡 TB | Đối chiếu sheet "40/40" chỉ 40/200 người, làm thủ công | Đọc `CLAUDE.md` | **Đã sửa 11/12/2026** | `verify_sheet.py`: tính sheet bằng LibreOffice, so với oracle 216 ca (T01–T12, 5 ca biên, 200 người) → 216/216 khớp. Chạy với sheet cũ → bắt 4 lệch (T11, L01, L02, L03) |
| L10 | ⚪ Thấp | `gen.py` crash ở `print` trên console Windows (cp1252), sau khi đã lưu file | Chạy thật | Mở (có cách tránh) | Đặt `PYTHONIOENCODING=utf-8` |
| L11 | ⚪ Thấp | `ky_da_tra` có thể > `so_ky` (validation 0–120) | Đọc validation | Mở (oracle đã chặn) | Sheet: validation `J ≤ F` |
| L12 | 🟡 TB | Lệch đặc tả – code: T11, R07, R01 | Đối chiếu `SPEC.md` | **Đã xử lý 11/12/2026**: đặc tả (D03) + code (L03) | R07, R01 code đã đúng theo D03 |
| L13 | 🟡 TB | Ngưỡng R02 (5 khoản, 1 triệu) và R05 (7 ngày) viết cứng trong công thức, trái đặc tả "mọi ngưỡng cấu hình được" | Đọc `build.py` | **Đã sửa 11/12/2026 (D04)** | Đưa ra `rules.json` và sheet "Hồ sơ" B13–B15. Hồi quy: dữ liệu + đáp án giả lập không đổi; sheet chỉ đổi đúng các ô dự kiến |
| L14 | ⚪ Thấp | `SPEC.md` dòng 3 có chữ rác, dòng 25 escape sai `&#91;…\]`, mất sơ đồ flow | Đọc `SPEC.md` | Mở | Sửa khi đồng bộ với Claude Doc |
