# Nhật ký quyết định

Mỗi mục: bối cảnh → quyết định → lý do → hệ quả.

**Phân loại:** 🔴 **Quyết định lớn** (tiêu đề to, đỏ) = đổi lộ trình, kiến trúc, phạm vi sản phẩm hoặc quy trình. 🔹 Quyết định thường = chốt chi tiết một quy tắc, ngưỡng, câu chữ.

Quyết định đổi quy tắc/ngưỡng phải cập nhật đặc tả (Claude Doc + `SPEC.md`) trước khi sửa sheet/code.

---

# 🔴 <span style="color:#c00">D01 — Sửa lỗi logic trước, chưa đi tìm bộ dữ liệu thật (11/12/2026)</span>

**Bối cảnh:** rà toàn bộ `build.py`, `gen.py`, `SPEC.md` phát hiện 12 vấn đề: dòng thiếu tên bị bỏ qua, thu nhập trống ra Xanh, T11 chưa chặn, 47/256 khoản giả lập vi phạm T11, thiếu ca biên, chưa có test tự động… (chi tiết: `ISSUES.md`). Đề xuất ban đầu: tìm bộ dữ liệu thật trước.

**Quyết định:** sửa lỗi logic và bổ sung test trước; nguồn dữ liệu thật ở V0 là khảo sát 5–10 người, chỉ gửi sau khi sửa xong.

**Lý do:**
- Cả 12 vấn đề là lỗi logic/kiểm thử; dữ liệu thật không sửa được lỗi nào.
- Quy trình model validation: kiểm phép tính bằng ca biết đáp án (T01–T12) trước, backtest dữ liệu thật sau.
- Dữ liệu thật không có nhãn "đáng ra phải Đỏ" → không kiểm được code đúng/sai, chỉ hiệu chỉnh được ngưỡng (V3).
- Dữ liệu công khai không có chi tiết cấp từng khoản (APR, ngày đến hạn, BNPL, vay người quen) cho người Việt.
- Gửi sheet còn lỗi cho người thật → cảnh báo sai, mất niềm tin, mất mẫu (mỗi người chỉ hỏi được một lần).

**Hệ quả:**
- Thứ tự: chốt T11/R07/R01 → viết test T01–T12 + ca biên → sửa `build.py`, `gen.py` → đối chiếu lại sheet → gửi khảo sát.
- Sửa `gen.py` làm đổi dữ liệu giả lập → đáp án đối chiếu 40/40 cũ hết hiệu lực, phải đối chiếu lại.
- Đề xuất mở (chưa chốt): backtest ngưỡng R01 bằng Home Credit (Kaggle; `AMT_ANNUITY / AMT_INCOME_TOTAL` ~ DSR, nhãn `TARGET`), chạy song song, không chặn các bước khác.

---

# 🔴 <span style="color:#c00">D02 — Phần AI đặt ở V2.5, chỉ làm lớp giải thích (11/12/2026)</span>

**Bối cảnh:** đề xuất làm "AI phân tích / cố vấn rủi ro" để cân bằng các khoản nợ, vì chỉ cảnh báo thì quá đơn giản.

**Quyết định:**
- Giữ mục tiêu: giá trị nằm ở "nên làm gì" (cân bằng nợ), không chỉ nhắc hạn.
- Lõi cân bằng nợ là **engine tất định** ở V2: mô phỏng dòng tiền theo tháng, avalanche/snowball, "dồn thêm X vào khoản Y thì sao". Có oracle và test.
- **LLM vào V2.5**, sau engine V2: chỉ giải thích kết quả engine và hỏi gợi nhắc khoản bị quên. LLM không tự tính.

**Lý do:**
- Cân bằng nợ là bài toán tính toán có đáp án đúng, test được; LLM tính tiền sai số học và không tất định.
- Giữ luận điểm portfolio: mô hình giải thích được, kiểm toán được, có oracle.
- Gọi API LLM = dữ liệu lương/nợ rời máy → trái đặc tả và Luật 91/2025/QH15 (dữ liệu tài chính nhạy cảm).
- LLM tự khuyên có thể gợi ý vay đảo nợ → trái đặc tả, gây hại thật.
- Đầu vào người dùng thường khai thấp rủi ro; LLM diễn đạt thuyết phục trên số sai còn nguy hiểm hơn quy tắc cứng.

**Điều kiện bắt đầu V2.5:**
1. Engine V2 ổn định, có test.
2. Khảo sát cho thấy người dùng cần giải thích; không ai cần thì bỏ.
3. Có giải pháp riêng tư: chỉ gửi số ẩn danh (DSR, APR, không tên khoản) + đồng ý rõ ràng, hoặc model chạy trên máy.

**Bộ kiểm định LLM (viết trước prompt):**
- Mọi con số trong câu trả lời khớp engine.
- Không bao giờ gợi ý vay thêm để trả nợ.
- Đỏ ở R04, R07, R08 kèm kênh trợ giúp.
- Giọng không phán xét.

**Hệ quả:** thay mục "Tạm gác: chatbot AI" trong `CLAUDE.md`. Lộ trình trong đặc tả (Claude Doc + `SPEC.md`) cần thêm V2.5.

---

## 🔹 D03 — Chốt P01–P03: T11, R07, R01 (11/12/2026)

**Bối cảnh:** đặc tả và code lệch nhau ở 3 chỗ, phát hiện khi rà `SPEC.md` với `build.py` / `gen.py`.

**Quyết định:**
- **P01 – T11:** `so_ky × tien_moi_ky < so_tien_nhan` → dữ liệu không hợp lệ, chặn khi nhập. `=` → hợp lệ, APR = 0 (BNPL không lãi, ca T06).
- **P02 – R07:** bật Đỏ khi có **khoản đang trả** (kỳ còn lại > 0) với mục đích "Trả khoản khác", không chỉ "khoản mới". Giữ cách code đang làm, sửa câu chữ đặc tả.
- **P03 – R01:** V0 chỉ xét DSR tháng hiện tại (M = tổng tiền mỗi kỳ của khoản đang trả). Điều kiện "tháng tới" áp dụng từ V1, khi có lịch trả.

**Lý do:**
- P01: trả ít hơn số nhận là vô lý với khoản vay; cho APR 0 sẽ che lỗi nhập (người dùng ghi nhầm số tiền) thay vì báo.
- P02: "khoản mới" không đo được ở V0 (không có ngày bắt đầu); một khoản vay đảo nợ cũ vẫn còn trả thì rủi ro nợ chồng nợ vẫn còn.
- P03: V0 không có lịch trả theo tháng; ghi rõ để không ai tưởng sheet đã xét tháng tới.

**Hệ quả:**
- Đã sửa `SPEC.md` (công thức APR, R01, R07, T11) và `CLAUDE.md`. **Bản Claude Doc online chưa sửa** — cần đồng bộ.
- Code phải sửa theo: `build.py` dòng 118 và `gen.py` dòng 96 đang dùng `<=` → APR 0; sheet cần validation chặn `F*G<E`; `gen.py` đang sinh 47/256 khoản vi phạm (làm tròn `r1000` xuống).
- R07 và R01: code hiện đã đúng theo quyết định, không phải sửa.

---

# 🔴 <span style="color:#c00">D04 — Áp dụng quản trị mô hình cho bộ quy tắc (11/12/2026)</span>

**Bối cảnh:** muốn cập nhật quy tắc về sau mà không phải làm lại toàn bộ. Hiện ngưỡng nằm ở 3 nơi (sheet "Hồ sơ", hằng số trong `gen.py`, số viết cứng trong công thức `build.py`: 5 khoản, 1 triệu, 7 ngày); không có phiên bản; không biết kết quả nào tính bằng bộ quy tắc nào.

**Quyết định:** áp dụng quản trị mô hình gọn nhẹ (chi tiết ở mục "Quản trị mô hình" trong đặc tả):
- `rules.json` là nguồn duy nhất của ngưỡng và trạng thái áp dụng R01–R08, có số phiên bản.
- `build.py` và `gen.py` đọc từ `rules.json`; sheet và dữ liệu giả lập in phiên bản bộ quy tắc.
- Phiên bản `MAJOR.MINOR.PATCH`; quy trình đổi quy tắc cố định; nhật ký lỗi `ISSUES.md`.
- V1: quy tắc là dữ liệu (cấu hình), chỉ số là code, engine đọc cấu hình.

**Lý do:**
- Đổi ngưỡng chỉ sửa một chỗ, không lệch giữa sheet và oracle.
- Truy vết được: kết quả nào, phiên bản nào, quyết định nào.
- Đúng thực hành model governance ở ngân hàng (kiểm kê, phiên bản, kiểm soát thay đổi, theo dõi lỗi) → bằng chứng kỹ năng cho portfolio.

**Hệ quả:**
- 3 ngưỡng viết cứng (5 khoản, 1 triệu, 7 ngày) đưa ra sheet "Hồ sơ", người dùng chỉnh được như đặc tả yêu cầu.
- Phiên bản khởi đầu `1.0.0` = bộ quy tắc V0 sau D03.
- Template Google Sheets online phải tạo lại từ `build.py` và tải lên lại.

---

## 🔹 D05 — Dùng bộ 10 hồ sơ làm dữ liệu khảo sát V0 (11/12/2026)

**Bối cảnh:** rà bộ 10 hồ sơ CSV phát hiện dấu hiệu dữ liệu do AI tạo/chỉnh (L20). Chủ dự án xác nhận đây là dữ liệu người thật và **chịu trách nhiệm về nguồn**.

**Quyết định:**
- Coi bộ 10 hồ sơ (`Canh_Bao_Som_No_Ca_Nhan_10_Ho_So_Ban_Sao.zip`) là dữ liệu khảo sát V0, ẩn danh S01–S10.
- Bộ 5 hồ sơ AI gom (`…_5_Ho_So.zip`) bị thay thế: công thức sai (L15–L17), số liệu lệch với bộ 10.
- Mức cảnh báo lấy theo oracle (đã khớp 10/10 với cột tự tính), không theo nhãn tên file.

**Lý do:** chủ dự án quyết định về nguồn dữ liệu. Bằng chứng ở L20 giữ nguyên để truy vết.

**Hệ quả:** mọi kết luận từ khảo sát ghi "nguồn: chủ dự án xác nhận, chưa kiểm chứng độc lập". Khảo sát các đợt sau: nhận file/ảnh gốc, gom bằng script, không qua AI.

---

## 🔹 D06 — Chốt P05: danh mục mới + chặn giá trị lạ (11/12/2026)

**Bối cảnh:** khảo sát V0 (D05) dùng nhiều giá trị ngoài danh mục; S09 mất R07 vì "Trả nợ khoản khác" ≠ "Trả khoản khác" (L18).

**Quyết định:**
- Bên cho vay: thêm "Ngân hàng" (nhóm TCTD, miễn R04) và "Ví điện tử / BNPL" (ngoài nhóm TCTD, R04 vẫn xét — thận trọng).
- Mục đích: thêm "Học tập / Công việc", "Kinh doanh nhỏ". Loại: thêm "Vay ngân hàng", "Vay tiêu dùng". Không đổi tên giá trị cũ.
- Quy tắc tham chiếu nhóm (`nhom` trong `rules.json`), không viết cứng chuỗi.
- Giá trị ngoài danh mục → chặn (oracle: ValueError; sheet: "Sai số liệu" → "Kiểm tra lại dữ liệu").
- Đồng nghĩa ("Trả nợ khoản khác", "Y tế / Khẩn cấp", "Cá nhân / Người quen", "Vay cá nhân / người quen") chỉ ánh xạ ở bước nhập dữ liệu ngoài (`oracle.normalize`).

**Phiên bản:** quy tắc 1.0.0 → **2.0.0** (MAJOR: đổi logic kiểm tra đầu vào và nhóm R04).

---

# 🔴 <span style="color:#c00">D07 — Mục tiêu sản phẩm: cá nhân hóa theo người dùng (11/12/2026)</span>

**Bối cảnh:** mỗi người một mức lương, một hoàn cảnh; ngưỡng chung (DSR 30/50%…) phần lớn chưa có căn cứ — chỉ 2/9 ngưỡng có luật (Điều 468 BLDS, Điều 201 BLHS). Chủ dự án muốn người dùng tự đặt ngưỡng, hệ thống chỉ gợi ý.

**Quyết định:**
1. **Cá nhân hóa là mục tiêu sản phẩm** từ nay: mọi tính năng mới phải trả lời "điều chỉnh theo từng người thế nào".
2. **Hai loại ngưỡng:**
   - *Theo luật* — **khóa**, người dùng không sửa: lãi 20%/năm (Điều 468 BLDS), lãi ≥ 100%/năm với bên ngoài TCTD (Điều 201 BLHS).
   - *Cá nhân hóa* — người dùng tự đặt: DSR Vàng/Đỏ, lãi Đỏ 50%, dồn hạn (15%, 7 ngày), khoản nhỏ (1 triệu, 5 khoản). Mặc định = giá trị gợi ý **kèm nguồn** (luật, mốc tài chính hoặc chuyên gia — nguồn chốt sau, P14).
3. **Chống tự tắt cảnh báo:** ngưỡng cá nhân chỉ sửa trong khoảng cho phép (P12); khi khác mặc định, hiện song song "theo ngưỡng của bạn" và "theo ngưỡng gợi ý", và ghi "đang dùng ngưỡng tự đặt" trên sheet/bản xuất.
4. **Lãi suất vẫn do hệ thống tính** (IRR từ số tiền nhận, số kỳ, tiền mỗi kỳ); người dùng không nhập lãi. Kết nối ngân hàng sau này chỉ thay nguồn đầu vào, công thức và test giữ nguyên.

**Lý do:** ngưỡng cố định áp cho mọi mức lương dễ báo sai; nhưng cho sửa tự do thì người đang nợ nhiều có thể nâng ngưỡng để "hết Đỏ" → mô hình mất tác dụng. Ngưỡng luật không phải sở thích nên không cho sửa.

**Hệ quả:**
- Phải đổi sheet Hồ sơ (khóa ô ngưỡng luật, kiểm khoảng, cột mức "theo gợi ý") và oracle (tính 2 bộ mức) → MAJOR khi làm (3.0.0). Làm theo quy trình D04: đặc tả → test → code → verify.
- Mở P11–P14 (bảng dưới).

---

# 🔴 <span style="color:#c00">D08 — Thêm mức Cam giữa Vàng và Đỏ (12/12/2026)</span>

**Bối cảnh:** chủ dự án muốn phân biệt "bắt đầu đáng để ý" và "sắp nguy hiểm": Vàng nhắc ít, Cam nhắc nhiều hơn, trước khi thành Đỏ.

**Quyết định:**
1. Thang 4 mức: **Xanh < Vàng < Cam < Đỏ**. Mức tổng = mức nặng nhất.
2. Ngưỡng Cam (gợi ý, **phán đoán**, người dùng chỉnh được theo D07):
   - R01 DSR ≥ 40% (giữa Vàng 30% và Đỏ 50%).
   - R03 APR ≥ 35%/năm (giữa 20% và 50%).
   - R05 dồn hạn ≥ 25% thu nhập.
   - R02 bật **cả hai** điều kiện (≥ 5 khoản nhỏ **và** tổng còn phải trả ≥ 1 tháng thu nhập).
   - Không có Cam: R04 (2 ngưỡng luật, khóa), R07, R08 (Đỏ), R06 (tắt).
3. Tần suất nhắc theo mức (gắn P11, người dùng chỉnh được, riêng Đỏ không tắt được): Xanh không nhắc; Vàng ít (gợi ý 1 lần/tuần); Cam nhiều hơn (gợi ý mỗi lần mở + 3 lần/tuần); Đỏ ngay và mỗi ngày, kèm dòng trợ giúp. V0 (sheet) chỉ có màu, chưa có thông báo.

**Hệ quả:**
- Đổi logic + thang mức → MAJOR. **Gộp vào 3.0.0 cùng D07** (một lần đổi sheet, một lần tải lại).
- Ca chuẩn đổi kết quả: **T04** (APR 39,2%) Vàng → **Cam**. Các ca khác giữ nguyên. Cần thêm ca biên Cam (DSR 40%, APR 35%, dồn hạn 25%, R02 đủ 2 điều kiện).
- Code phải sửa: `WORST` (oracle), chuỗi IF + định dạng màu (build.py), `rules.json` (ngưỡng `*_cam`), test, verify_sheet.
- Nên chuyển danh sách mức vào `rules.json` để lần sau thêm mức không phải sửa code.

**Trạng thái:** đã làm ở 3.0.0 (12/12/2026) cùng D07; `rules.json` có `muc`, `khoa`, `khoang`, `thu_tu`. Test 37/37, verify 234/234, Google Sheets 4/4.

---

## 🔹 D09 — Chốt P11: câu nhắn theo quy tắc × mức (12/12/2026)

**Quyết định:** làm `messages.json` (16 ô × 3 câu), hàm `loi_nhan.py` (oracle cho câu nhắn) và cột "Lời nhắn" trên sheet Cảnh báo. Đỏ nghiêm túc + dòng trợ giúp cho **mọi** quy tắc Đỏ (rộng hơn SPEC cũ chỉ R04/R07/R08, theo CLAUDE.md "cảnh báo Đỏ kèm hướng dẫn"). Chỗ trống chỉ dùng chỉ số tổng hợp (không dùng tên khoản, tiền VND) để sheet hiển thị giống hệt oracle bất kể ngôn ngữ máy (dấu phẩy/chấm thập phân).

**Hệ quả:** PATCH 3.0.1 (chỉ thêm câu chữ, không đổi logic mức). Test riêng `test_loi_nhan.py`; `verify_sheet.py` so cả cột Lời nhắn.

## 🔹 D10 — Chốt P10: phí một lần nhập bằng "số tiền thực nhận" (12/12/2026)

**Bối cảnh:** phí chuyển đổi trả góp 0%, phí bảo hiểm khoản vay, phí trừ lúc giải ngân làm người dùng phân vân nhập giá gốc hay số sau phí: 6/20 hồ sơ qua 2 đợt khảo sát (V0: S02, S03, S10; đợt 2: S11, S12, S15). Nhập giá gốc → APR = 0 → R03 báo thấp rủi ro (P04).

**Quyết định:** không thêm biến. `so_tien_nhan` = số tiền thực vào tay / giá món hàng **sau khi trừ mọi phí trả một lần** (phí trả lúc đầu hoặc trừ thẳng vào khoản vay). Phí đã tính trong tiền mỗi kỳ thì không trừ lại. APR và chi phí vay tự phản ánh phí. Sửa tiêu đề cột E, dòng Hướng dẫn và ví dụ.

**Hệ quả:** PATCH 3.0.2 (chỉ câu chữ, công thức không đổi). Thêm T13 (trả góp 0% 1,8tr, 6 × 300k, phí 5% → thực nhận 1,71tr → APR ≈ 19,4%, chi phí 90k; nhập giá gốc → APR 0).

## 🔹 D11 — Chốt P15: "Kỳ đã trả" chỉ tính kỳ đã đóng xong (12/12/2026)

**Bối cảnh:** S17 (khảo sát đợt 2) đang trễ hạn, không biết "Kỳ đã trả" có tính kỳ đang trễ không.

**Quyết định:** `ky_da_tra` = số kỳ **đã đóng đủ tiền**. Kỳ đang trễ (chưa đóng) không tính; đánh dấu riêng ở `dang_tre_han`. Cách hiểu này cho kỳ còn lại và tiền còn phải trả lớn hơn → không báo thấp rủi ro (P04).

**Hệ quả:** PATCH 3.0.3 (tiêu đề cột J + 1 dòng Hướng dẫn; công thức không đổi, không thêm test tính toán).

# 🔴 <span style="color:#c00">D12 — Chốt P08: thẻ tín dụng dư nợ quay vòng + quy tắc R09 (12/12/2026)</span>

**Bối cảnh:** dư nợ thẻ trả tối thiểu không nhập được vào bảng "Khoản nợ" (không có số kỳ cố định): 5 lần nhắc qua 2 đợt khảo sát (V0: S03, S04; đợt 2: S13, S14, S18). Trả tối thiểu là bẫy nợ điển hình: lãi thẻ ~30–40%/năm, trả hết mất nhiều năm hoặc không bao giờ hết.

**Chủ dự án chọn (12/12/2026), cả 3 theo phương án đề xuất:**
1. **Lãi do hệ thống tính** (giữ D07): người dùng nhập dư nợ sao kê + **tiền lãi trên sao kê**; lãi tháng i = tiền lãi / dư nợ, lãi thật/năm = (1 + i)^12 − 1. Không bắt người dùng gõ % lãi.
2. **Thêm R09 "Bẫy trả tối thiểu"**: trả mỗi tháng ≤ tiền lãi → **Đỏ** (nợ không bao giờ hết); số tháng trả hết > `the_so_thang_vang` (gợi ý 24, chỉnh 12–60) → **Vàng**.
3. **Sheet riêng "Thẻ tín dụng"** (10 dòng); sheet "Khoản nợ" giữ nguyên cột.

**Thẻ ảnh hưởng quy tắc cũ:** cộng tiền trả/tháng vào M (R01, DSR) và dồn hạn (R05); lãi thật vào lãi cao nhất (R03); trễ hạn vào R08. Không vào R02 (không phải khoản trả góp nhỏ), không vào R04 (bên phát hành thẻ là TCTD), không vào R07 (không có mục đích).

**Hệ quả:** MAJOR 4.0.0 (thêm quy tắc, thêm nhánh nhập). Ca T14–T17. Shortcut: dùng lãi tháng của sao kê gần nhất làm lãi cố định, bỏ qua phí thường niên và lãi rút tiền mặt khác mức — sửa ở V2 khi có engine dòng tiền.

---

# 🔴 <span style="color:#c00">D13 — Kiến trúc và phạm vi V1.0: web tĩnh HTML + JS thuần, ngang sheet 4.0.0 (13/12/2026)</span>

**Bối cảnh:** bộ quy tắc 4.0.0 ổn định (44 + 13 test, sheet khớp oracle 249/249). Sheet không làm được trọn D07/D09: lời nhắn ngẫu nhiên, ngưỡng có giới hạn rõ ràng, dùng trên điện thoại. Chủ dự án đồng ý làm V1 theo đề xuất (13/12/2026).

**Quyết định:**
1. **Công nghệ:** trang tĩnh HTML + JavaScript thuần (ES module), không thư viện, không bước build. Engine là module JS hàm thuần, chạy được cả trong trình duyệt và Node (để test).
2. **Một nguồn cấu hình:** app đọc thẳng `rules.json` và `messages.json` ở gốc repo, không chép ra bản thứ hai.
3. **Engine độc lập với oracle (D04):** viết từ `SPEC.md`, không dịch từ `oracle.py`. Kiểm bằng file đáp án `golden.json` do oracle sinh; engine phải khớp 100%.
4. **Phạm vi V1.0 = ngang sheet 4.0.0** + lời nhắn ngẫu nhiên + kiểm tra trước khi mua (T10) + xuất/nhập JSON + nút xóa hết. Lịch trả, `ngay_bat_dau`, `ky_da_tra` tự tính, R01 tháng tới để V1.1.
5. **Dữ liệu chỉ ở trình duyệt** (localStorage); trang không gửi yêu cầu mạng nào ngoài tải file của chính nó.

**Phương án đã loại:**
- React + Vite: nhiều phụ thuộc, phải build; không thêm giá trị cho mục tiêu "kiểm soát được mô hình".
- Python/Streamlit: người dùng phải cài Python, không chạy trên điện thoại; dễ dùng chung code với oracle → mất tính độc lập (trái D04).

**Cá nhân hóa (D07):** ngưỡng tự đặt trong khoảng, luôn hiện song song mức theo gợi ý; lời nhắn chọn ngẫu nhiên trong ≥ 3 câu; dữ liệu là của riêng người dùng, xuất/xóa được.

**Hệ quả:** phiên bản app tách khỏi phiên bản quy tắc (app V1.0.0 chạy quy tắc 4.0.0). Thêm `phien_ban_du_lieu` vào file xuất. Chi tiết trong `SPEC.md`, mục "Đặc tả V1". Chưa có thay đổi quy tắc → `rules.json` giữ 4.0.0.

## 🔹 D14 — Tạm chấp nhận câu chữ R04 khi chưa có người duyệt pháp lý (13/12/2026)

**Bối cảnh:** R04 và câu nhắn R04 dẫn Điều 468 BLDS 2015 (trần 20%/năm, TCTD được miễn) và Điều 201 BLHS (gấp 5 lần trần). Từ 3.0.1 vẫn ghi "cần người có chuyên môn pháp lý duyệt", chưa tìm được người duyệt.

**Quyết định:** chủ dự án **tạm chấp nhận** câu chữ R04 hiện hành cho khảo sát, portfolio và bản thử V1. Ngưỡng R04 vẫn khóa theo luật, logic không đổi.

**Điều kiện giữ:** câu nhắn chỉ nói "dấu hiệu", không kết luận khoản vay là trái luật; Đỏ luôn kèm dòng trợ giúp pháp lý miễn phí; app ghi "không phải tư vấn pháp lý".

**Cập nhật 15/12/2026:** chủ dự án xác nhận app là bản tham khảo, **chưa đưa vào kinh doanh**. Đưa lên mạng cho người khảo sát dùng thử (P17) không cần duyệt câu chữ; chỉ bắt buộc duyệt trước khi kinh doanh.

**Mở lại khi:** đưa vào kinh doanh, hoặc có người có chuyên môn pháp lý đồng ý duyệt, hoặc văn bản luật thay đổi. Đây là rủi ro đã biết và được chấp nhận, không phải đã đóng.

**Hệ quả:** không đổi phiên bản quy tắc (không đổi câu chữ, ngưỡng hay logic).

# 🔴 <span style="color:#c00">D15 — Thêm kiểu trả "Trả lãi, gốc cuối kỳ" (quy tắc 5.0.0, 13/12/2026)</span>

**Bối cảnh:** L34. Chủ dự án thử app với một khoản vay người quen (nhận 5 triệu, 12 kỳ, 800 nghìn/kỳ). Mô hình chỉ hiểu trả đều (mỗi kỳ gồm gốc + lãi). Vay người quen và vay ngoài hay theo kiểu mỗi tháng chỉ trả lãi, cuối kỳ trả nguyên gốc; khi đó APR thật ≈ 493,6% nhưng app ra 281,6%, và tháng trả gốc không được tính vào DSR. Mô hình cảnh báo **báo thấp rủi ro** là lỗi nặng nhất (P04).

**Quyết định:**
- Thêm biến tùy chọn `kieu_tra` (danh mục: "Trả đều" mặc định, "Trả lãi, gốc cuối kỳ"; nhóm `goc_cuoi_ky`). Dữ liệu cũ không có biến này = Trả đều (quy tắc mở rộng 1), nên `phien_ban_du_lieu` giữ 1.
- Công thức 8 trong SPEC: APR = (1 + I/P)^12 − 1; chi phí = n × I; còn phải trả cộng gốc; **tiền kỳ tới** = I + P khi chỉ còn 1 kỳ. M, R01, R02, R05 dùng tiền kỳ tới thay tiền mỗi kỳ.
- Không áp chặn T11 cho kiểu này (n × I < P là bình thường).
- Oracle giải bằng IRR chia đôi trên dòng tiền (không dùng công thức đóng), sheet dùng công thức đóng → hai cách tính độc lập.

**Cá nhân hóa (D07):** người dùng khai đúng kiểu trả của chính khoản mình; ngưỡng không đổi.

**Giản lược:** gốc cuối kỳ = số tiền thực nhận. Vay bị trừ trước ("vay 10 nhận 8") vẫn bị tính thấp → P19.

**Hệ quả:** đổi logic → MAJOR **5.0.0**. Ca mới T18–T21. Sheet thêm cột T (kiểu trả, nhập) và U (tiền kỳ tới, tính). Engine V1 do phiên engine độc lập sửa từ SPEC.

---

# 🔴 <span style="color:#c00">D16 — Thử sốc thu nhập (stress test cá nhân), chỉ trên web (quy tắc 5.1.0, 13/12/2026)</span>

**Bối cảnh:** chủ dự án chọn hướng khác biệt với thị trường. Ngân hàng nào cũng stress test danh mục, nhưng app cá nhân chưa trả lời câu "nếu thu nhập giảm thì sao, trụ được bao lâu". Đúng hồ sơ quản trị rủi ro của dự án.

**Quyết định:**
- Thêm màn xem thử (như Thử mua, không lưu kết quả). Người dùng chọn mức sốc `muc_soc` = phần thu nhập bị mất. App hiện:
  - mức cảnh báo và chỉ số khi thu nhập còn thu_nhap × (1 − muc_soc), tính bằng đúng bộ quy tắc R01–R09 (không có quy tắc mới);
  - số tháng trụ được bằng tiền dự phòng, mô phỏng từng tháng theo lịch còn lại của từng khoản và thẻ (công thức 9 trong SPEC).
- Biến mới, tùy chọn: `tien_du_phong` (hồ sơ, mặc định 0). `phien_ban_du_lieu` giữ 1.
- Mức sốc gợi ý nằm trong `rules.json` (`thu_soc`):
  - 20%: mất thu nhập phụ hoặc thưởng. **Chưa có nguồn**, ghi rõ là gợi ý.
  - 40%: thất nghiệp có trợ cấp. Trợ cấp = 60% bình quân lương đóng bảo hiểm thất nghiệp (Điều 39 Luật Việc làm 74/2025/QH15, hiệu lực 01/01/2026). Trợ cấp có thời hạn 3–12 tháng; giản lược coi là kéo dài.
  - 100%: mất hẳn thu nhập (làm tự do, không đóng bảo hiểm thất nghiệp).
- **Không đổi mức cảnh báo chung**, không đổi kết quả mọi ca cũ. Golden cũ phải giữ nguyên, dùng làm phép thử hồi quy.
- Chỉ làm trên web. Sheet giữ nguyên công thức, chỉ in phiên bản mới.

**Cá nhân hóa (D07):** người dùng tự chọn mức sốc trong khoảng 5–100%, tự khai tiền dự phòng và chi thiết yếu. Kết quả theo lịch trả của chính các khoản của họ.

**Giản lược** (đều ghi trong SPEC):
- Không mô hình khoản đang trễ hạn.
- Thẻ trả đủ `tra_moi_thang` cả tháng cuối, nên kết quả hơi thận trọng.
- Chi thiết yếu trống thì tính là 0, nên kết quả lạc quan; app phải nói rõ.

**Hệ quả:**
- Thêm tham số cấu hình nhưng không đổi logic cảnh báo → MINOR **5.1.0**.
- Ca mới T22–T29.
- Engine thêm hàm `thuSoc`, do phiên engine độc lập viết từ SPEC.
- Mô phỏng tháng ở đây là bản nhỏ của bộ mô phỏng dòng tiền V2. Khi làm V2 thì dùng lại, không viết lần hai.

---

# 🔴 <span style="color:#c00">D17 — Tạm ngừng phát triển, củng cố bản web đã có (16/12/2026)</span>

**Bối cảnh:** sau D16 và các đề xuất P23–P25, phạm vi bắt đầu lan man: mỗi ý tưởng mới kéo theo quy tắc, kiểu trả, giao diện mới. Kiểm đối thủ (15/12, xem P25) cho thấy phần ghi chép và nhắc hạn thị trường đã làm; giá trị riêng của dự án là lớp đo rủi ro và quy trình kiểm chứng. Mục tiêu dự án là bằng chứng kỹ năng cho hồ sơ xin việc (risk analyst hoặc fintech dev), nên chiều sâu và độ tin cậy của phần đã có quan trọng hơn thêm tính năng.

**Quyết định:**
- **Tạm ngừng phát triển tính năng.** Không thêm quy tắc, kiểu trả, biến hay màn mới; không bắt đầu V2, V2.5, V3. Bộ quy tắc đứng ở **5.1.0**.
- **Mọi mục trong bảng "Chờ chốt" coi là hoãn** cho đến khi gỡ D17, trừ việc dọn bảng.
- **Chỉ làm việc củng cố**, theo thứ tự:
  1. Báo cáo kiểm định mô hình `VALIDATION.md` (viết bản đầu ngay, cập nhật sau mục 4–5).
  2. Dọn bảng "Chờ chốt": đóng hoặc ghi hoãn từng mục, chốt vai trò của Google Sheets.
  3. CI trên GitHub Actions chạy toàn bộ test mỗi lần push.
  4. Rà căn cứ từng ngưỡng (P14): mỗi ngưỡng có nguồn hoặc ghi rõ là phán đoán.
  5. Phân tích độ nhạy ngưỡng trên dữ liệu giả lập và khảo sát, chỉ dùng oracle sẵn có.
  6. Ghi rõ hạn chế tính tiền bằng số thực và sai số cho phép.
  7. Giao diện: đơn giản hóa cách hiển thị theo mockup của chủ dự án; không đổi engine, không đổi kết quả.
- Việc củng cố mà đổi được kết quả (sửa lỗi tính) vẫn theo quy trình D04: ghi lỗi → đặc tả → test → code → đối chiếu.

**Cá nhân hóa (D07):** không có tính năng mới nên không phát sinh câu hỏi cá nhân hóa; giữ nguyên cơ chế ngưỡng tự đặt và mức theo ngưỡng gợi ý.

**Điều kiện gỡ:** xong 7 việc trên, hoặc chủ dự án quyết định khác (ghi quyết định mới).

---

## 🔹 D18 — Google Sheets đóng băng ở template 4.0.0, web là bản chính (16/12/2026)

**Bối cảnh:** D17 việc 2. Bộ quy tắc đã lên 5.1.0 (D15 trả lãi gốc cuối kỳ, D16 thử sốc) nhưng template Google Sheets vẫn 4.0.0. Duy trì hai nơi tốn công đối chiếu (`verify_sheet.py`, thử tay trên Sheets theo L21) mà không thêm giá trị khi web đã chạy được trên điện thoại (P17).

**Quyết định:**
- Template Google Sheets **đóng băng ở 4.0.0**, chỉ còn là công cụ khảo sát V0 và bằng chứng lịch sử. Không tải template 5.x lên.
- **Web là bản chính** để giới thiệu và cho người dùng thử.
- Giữ `build.py`, `verify_sheet.py` và kết quả 264/264 (5.0.0) để truy vết; không bắt buộc chạy lại sau mỗi thay đổi.
- Sheet 4.0.0 thiếu kiểu "trả lãi, gốc cuối kỳ" (D15) và thử sốc (D16): người dùng có khoản kiểu này phải dùng web (khoản sẽ bị tính như trả đều, báo thấp rủi ro như L34).

**Cá nhân hóa (D07):** không đổi; web có đủ ngưỡng tự đặt.

---

## Chờ chốt

**Từ 16/12/2026 (D17): tạm ngừng phát triển.** Bảng chia ba nhóm: đang củng cố; tạm hoãn (không bắt đầu cho đến khi gỡ D17); đã đóng (giữ để truy vết).

### Đang củng cố

| Mã | Vấn đề | Phương án đề xuất |
|---|---|---|
| P14 | Căn cứ cho ngưỡng gợi ý (DSR 30/50%, lãi Đỏ 50%, dồn hạn, khoản nhỏ) | **Củng cố (D17 việc 4):** rà lại từng ngưỡng, cập nhật `VALIDATION.md`. Tra nguồn (văn bản NHNN, chuẩn DTI quốc tế, nghiên cứu BNPL); ghi bảng "căn cứ ngưỡng" trong SPEC; không có nguồn → ghi "phán đoán, chờ hiệu chỉnh". **Đã tra 12/12/2026** → bảng trong SPEC: 2 luật, 2 chuẩn tham chiếu (DSR 50% ECB; DSR 30% yếu — quy tắc 20/10 gợi ý ~10% cho nợ tiêu dùng), 3 phán đoán. **Chốt 12/12:** chỉ 2 ngưỡng luật khóa (R04 20%, 100%); 7 ngưỡng còn lại là gợi ý chỉnh được, mặc định giữ nguyên (DSR Vàng 30%). Phát sinh: tách `apr_vang` R03/R04 ở 3.0.0 |

### Tạm hoãn (D17)

| Mã | Vấn đề | Phương án đề xuất |
|---|---|---|
| P04 | Đầu vào người dùng lệch về phía báo thấp rủi ro | **Phần lớn đã làm** (số tiền thực nhận: D10; `Không rõ` bên cho vay: D06). **Hoãn (D17):** hiện độ tin cậy khi thiếu ô. Hỏi "số tiền thực vào tài khoản"; `Không rõ` bên cho vay xử lý như không phải TCTD; hiện độ tin cậy khi thiếu ô |
| P06 | Kỳ trả theo tuần / 14 ngày | **Hoãn (D17).** Thêm biến `don_vi_ky` (tháng/tuần/14 ngày), mặc định tháng; quy đổi về tháng khi tính DSR, APR |
| P09 | Phí phạt trễ hạn | **Hoãn (D17).** Thêm biến `phi_phat` tùy chọn, cộng vào nghĩa vụ tháng |
| P13 | Cá nhân hóa theo thu nhập: quy tắc "tiền còn lại sau nghĩa vụ + chi thiết yếu" | **Hoãn (D17).** Lưu ý: mã R09 đã dùng cho thẻ (D12), nếu làm phải đặt mã mới. Thêm quy tắc mới (R09): còn lại < X/tháng → Đỏ; X theo mốc tài chính (chuẩn nghèo, lương tối thiểu vùng…) — cân nhắc sau |
| P16 | Thu nhập không cố định ngày / nhiều nguồn (S16, S20 đợt 2) | **Hoãn (D17).** Cho nhập nhiều nguồn thu nhập, mỗi nguồn có ngày nhận; dồn hạn tính theo ngày nhận chính. Cần đặc tả + biến mới — cân nhắc ở V1 |
| P18 | Quảng cáo gợi ý bảo hiểm khoản vay (bảo hiểm trả nợ thay) trong app, người dùng tự liên hệ — ý của chủ dự án 13/12/2026 | **Hoãn (D17).** **Hoãn, xem lại sau V3** (khi có người dùng thật). Xung đột hiện tại: nguyên tắc "không giới thiệu khoản vay, không nhận hoa hồng"; cam kết không cookie/analytics + CSP chặn kết nối ngoài (mạng quảng cáo cần theo dõi); người ở mức Đỏ là nhóm dễ tổn thương; làm yếu thông điệp "mô hình độc lập" của portfolio. Nếu mở lại phải có D mới sửa nguyên tắc đạo đức, và tối thiểu: ghi rõ "Quảng cáo", quảng cáo tĩnh không theo dõi, không hiện cạnh mức Đỏ, không gửi dữ liệu người dùng. Phương án thay thế không xung đột: mục giáo dục "Tìm hiểu bảo hiểm khoản vay" (quyền từ chối bảo hiểm bán kèm, link nguồn chính thống, không tên công ty) |
| P19 | Vay bị trừ trước khi giải ngân ("vay 10 nhận 8") theo kiểu trả lãi, gốc cuối kỳ: gốc phải trả > số tiền nhận (D15 giản lược) | **Hoãn (D17).** Thêm biến tùy chọn `goc_tra_cuoi` (mặc định = so\_tien\_nhan); dòng tiền cuối = I + goc\_tra\_cuoi, giải IRR. Cân nhắc khi khảo sát đợt 3 gặp ca thật |
| P20 | Các kiểu trả nợ chưa hỗ trợ (chủ dự án hỏi 13/12/2026; luật không giới hạn số kiểu — các bên tự thỏa thuận, BLDS 2015 Điều 463–471) | **Hoãn (D17).** **Hoãn (15/12/2026):** chủ dự án tạm chưa tính các kiểu trả nợ khác vì làm mô hình phức tạp thêm nhiều; không còn chặn việc tải template lên Sheets. Đã có: trả đều; trả lãi, gốc cuối kỳ (D15); thẻ quay vòng (D12); trả một lần nếu hạn 1 tháng. **Chưa có:** (2) gốc đều, lãi trên dư nợ giảm dần — phổ biến nhất ở ngân hàng; (4) trả một lần khi hạn nhiều tháng; (5b) thấu chi; (6) ân hạn gốc — vay vốn sinh viên NHCSXH; (7) kỳ theo ngày/tuần/quý — góp ngày; (8) balloon; (9) lãi thả nổi; (10) hụi/họ đã hốt (NĐ 19/2019). Đề xuất ưu tiên (2) và (6); chọn theo khảo sát đợt 3. Mỗi kiểu = biến/giá trị `kieu_tra` mới + công thức + ca kiểm thử + MAJOR. Tải template lên Sheets sau khi chốt đợt kiểu trả này |
| P21 | Bảng kiểm hợp đồng vay (không AI): người dùng trả lời có/không ~10 câu về hợp đồng của mình | **Hoãn (D17).** Quy tắc tất định, có test, không gửi dữ liệu đi. Câu dự kiến: phí trả trước hạn; bắt mua bảo hiểm kèm; lãi chậm trả vượt 150% lãi trong hạn; cho truy cập danh bạ / liên hệ người thân; số tiền ghi trên hợp đồng > số thực nhận; giữ giấy tờ gốc; … Mỗi "có" → cảnh báo + căn cứ + việc nên làm. **Căn cứ pháp lý từng câu phải kiểm văn bản hiện hành trước khi vào SPEC**, câu chữ cần người duyệt pháp lý (như D14). Không lưu file/ảnh hợp đồng (dữ liệu nhạy cảm, Luật BVDLCN) |
| P22 | AI đọc hợp đồng vay tìm điều khoản bất lợi | **Hoãn (D17).** **Hoãn đến V2.5 trở lên.** Lý do: gần tư vấn pháp lý (chưa có người duyệt, D14); bỏ sót = báo thấp rủi ro; phải gửi hợp đồng ra máy chủ AI (trái cam kết dữ liệu trên máy); D02 chỉ cho LLM giải thích kết quả engine. Điều kiện bắt đầu: có người có chuyên môn pháp lý duyệt; có bộ hợp đồng mẫu kèm đáp án để đo độ chính xác/bỏ sót; người dùng đồng ý rõ ràng gửi hợp đồng; P21 chạy trước làm chuẩn đối chiếu |
| P23 | Mục tiêu tiết kiệm tự cam kết: người dùng tự đặt một "khoản phải trả" hằng tháng cho mục tiêu (vd. mua xe) để hạn chế chi tiêu khác (chủ dự án đề xuất 13/12/2026) | **Hoãn (D17).** **Một nhánh trong cùng app, không tách app**: dùng chung thu nhập, ngày lương, khoản nợ, một file xuất. Biến dự kiến: tên mục tiêu, số tiền cần, số tháng hoặc tiền mỗi tháng, ngày để riêng tiền (gợi ý ngay sau ngày lương), số kỳ đã để. **Tách khỏi nợ thật**: không vào R01–R09, không đổi mức chung, không bao giờ ra Đỏ/lời nhắn trợ giúp pháp lý; chỉ số riêng "Đã cam kết" = (nợ + tiết kiệm) / thu nhập so với trần tự đặt, giọng nhắc. Thử mua báo "mục tiêu chậm thêm X tháng" (cá nhân hóa). App không giữ tiền, không ép được: nói rõ. Test/oracle/mục SPEC riêng. **Làm cùng V2** (dùng chung bộ mô phỏng dòng tiền theo tháng). Trước đó: thêm câu hỏi nhu cầu vào khảo sát đợt 3. Tách app riêng chỉ khi phình thành ghi chi tiêu hằng ngày hoặc khảo sát cho thấy nhóm người dùng khác hẳn |
| P24 | Kiến trúc "lịch trả": mô tả mỗi khoản bằng danh sách số tiền theo kỳ thay vì thêm biến cho từng kiểu trả (đề xuất 13/12/2026, nền cho P20) | **Hoãn (D17).** **Hoãn (15/12/2026) cùng P20.** `lich_tra = [kỳ 1, kỳ 2, …]`; mỗi `kieu_tra` là một hàm sinh lịch từ vài ô nhập: trả đều [a…a]; gốc cuối (D15) [I…I, I+P]; gốc đều lãi giảm dần (cần lãi suất tháng); ân hạn gốc (số tháng ân hạn + tiền sau ân hạn); tự nhập (dán lịch từ app vay). Công thức chung: APR = IRR trên dòng tiền (oracle đã làm vậy); chi phí vay = Σ lịch − tiền nhận; tiền kỳ tới = phần tử `ky_da_tra + 1`. Lợi: thêm kiểu trả không đổi R01–R09, mở R01 "tháng tới" (SPEC hẹn V1) để báo trước tiền trả tăng. Giá: Google Sheets khó chứa mảng → đề xuất giữ sheet 5.0.0 làm công cụ khảo sát, chỉ web theo lịch trả (cần quyết định lớn D); file xuất lên `phien_ban_du_lieu` 2 + chuyển đổi từ bản 1. Thứ tự: chốt D → chuyển trả đều + gốc cuối sang lịch, 265 ca golden phải giữ nguyên (hồi quy) → thêm gốc đều + ân hạn (6.0.0) → R01 tháng tới → sau: kỳ ngày/tuần, lãi thả nổi, hụi/họ. **Nguồn cần tra bản hiện hành trước khi vào SPEC:** TT 39/2016/TT-NHNN (phương thức, kỳ hạn trả nợ, ân hạn); TT 14/2017/TT-NHNN (phương pháp tính lãi theo dư nợ thực tế); quy định thẻ hiện hành (R09); Reg Z Appendix J (Mỹ, APR lịch trả không đều, kỳ lẻ); EU Consumer Credit Directive Annex I (APRC) — chuẩn ngoài để đối chiếu oracle |
| P25 | Quỹ trả nợ + nhắc qua lịch (chủ dự án đề xuất 15/12/2026 từ 2 người dùng mẫu: A trả góp 5tr, 500k × 9 tháng, chỉ cần được nhắc trước hạn, không hiểu "ngưỡng"; B vay người quen trả một cục sau 2 tháng, tự để riêng 500k/tháng, cần nhắc chuyển tiền vào tài khoản trả nợ) | **Hoãn (D17).** **Đề xuất, chưa chốt.** Gộp A và B thành một con số mỗi kỳ lương: **"Tháng này để riêng X"** = các kỳ trả góp đến hạn trước kỳ lương sau + phần góp quỹ cho các khoản trả một lần (số còn thiếu / số kỳ lương còn lại trước hạn, kiểu sinking fund của YNAB). Màn chính chỉ hiện X, tiến độ đã để riêng (người dùng tự bấm "Đã để riêng", app không kiểm được, mọi câu ghi "theo bạn ghi nhận") và hạn sắp tới; ngưỡng, mã R, DSR vào "Chi tiết". **R10 mới:** chậm tiến độ quỹ → Vàng; không còn kịp trước hạn → Đỏ, kèm gợi ý xin gia hạn sớm. **"Thêm vào lịch"** xuất `.ics` (không cần máy chủ), 2 loại nhắc cố định: ngày lương ("mở app xem số cần để riêng", không ghi số vì số đổi) và trước hạn trả góp (số cố định thì ghi được); lưu ý BYMONTHDAY=31 bị bỏ ở tháng ngắn. **Cần chốt:** kiểu khoản "trả một lần" có ngày hạn (trùng P20 mục 4); có tính số cần để riêng vào DSR không (đổi logic → 6.0.0); APR trả một lần = (A/P)^(12/n) − 1. **Không làm:** thông báo đẩy (cần máy chủ), liên kết ngân hàng (không bao giờ), P24. Đối thủ (kiểm 15/12/2026): Money Lover nhắc hạn ở Bills riêng, đúng ngày, nợ không có lãi/APR; MISA không thấy nhắc hạn nợ; YNAB sinking fund nhắc số cần góp; Undebt.it nhắc trước hạn qua SMS ở bản trả phí. Thứ tự: mockup giao diện của chủ dự án → D + SPEC → test/oracle → engine độc lập → giao diện → thử ~5 người ở khảo sát đợt 3 |

### Đã đóng

| Mã | Vấn đề | Phương án đề xuất |
|---|---|---|
| P07 | Vay chỉ trả lãi, gốc trả cuối kỳ (bullet) | **Đã chốt → D15** (trả lãi, gốc cuối kỳ, 5.0.0). Thêm biến `tien_ky_cuoi` tùy chọn; IRR dùng dòng tiền không đều |
| P08 | ~~Đã chốt → D12~~ Dư nợ thẻ tín dụng xoay vòng (không có số kỳ cố định) | Nhánh riêng: dư nợ + lãi suất thẻ + số tiền trả tối thiểu |
| P10 | ~~Đã chốt → D10~~ Phí một lần (phí chuyển đổi trả góp 0%, phí trừ lúc giải ngân) — S02, S03, S10 khảo sát V0 | Hướng dẫn nhập "số tiền thực nhận" (đã trừ phí) vào `so_tien_nhan`; APR tự phản ánh phí. Không thêm biến |
| P11 | ~~Đã chốt → D09~~ Thông báo thân thiện theo mức (ý của chủ dự án: giọng gần gũi kiểu Duolingo) | Bộ câu nhắn theo **quy tắc × mức** trong `messages.json`, chọn ngẫu nhiên; không phán xét, Đỏ giọng nghiêm túc + luôn kèm dòng trợ giúp pháp lý/công an. V0: ô "Lời nhắn" trên sheet; V1: toast; V2: thông báo đẩy. Đổi câu chữ = PATCH. Test: ≥ 3 câu mỗi ô, câu Đỏ có dòng trợ giúp, danh sách từ cấm |
| P12 | Khoảng cho phép sửa ngưỡng cá nhân (D07) | **Đã áp dụng từ 3.0.0** (khoảng trong `rules.json`). **Đề xuất 12/12, dùng trong 3.0.0** (bảng "Ngưỡng người dùng tự đặt" trong SPEC, `khoang` trong `rules.json`); thứ tự Vàng < Cam < Đỏ chặt. Phán đoán, hiệu chỉnh ở V3. **Khảo sát đợt 2:** 2/10 sửa (chỉ DSR: siết 25/35/45, nới 35/45/55), đều trong khoảng, không ai chạm biên → giữ khoảng |
| P15 | ~~Đã chốt → D11~~ "Kỳ đã trả" khi đang trễ hạn: có tính kỳ đang trễ không? (S17 đợt 2) | Ghi rõ trong Hướng dẫn + ghi chú cột: chỉ tính kỳ đã đóng xong. Đổi câu chữ = PATCH |
| P17 | Đưa app V1 lên mạng để mở trên điện thoại (D13) | **Đã chốt 15/12/2026: bật GitHub Pages** (nhánh `main`, thư mục gốc, có `.nojekyll`) → https://nguyenduchuyhoanghoithue-cmyk.github.io/du-an-ca-nhan-1-canh-bao-som-no-ca-nhan/web/. Thử trên link thật: T01 đúng, mọi yêu cầu mạng chỉ tới github.io. Không cần duyệt câu chữ trước vì app là bản tham khảo (D14). GitHub Pages từ repo công khai: chỉ là trang tĩnh, dữ liệu vẫn ở trình duyệt người dùng, không analytics, không tài nguyên bên thứ ba. Chạy tại máy: `python -m http.server --bind 127.0.0.1` ở gốc repo (L29). Chờ chủ dự án chốt khi V1.0 qua nghiệm thu |
