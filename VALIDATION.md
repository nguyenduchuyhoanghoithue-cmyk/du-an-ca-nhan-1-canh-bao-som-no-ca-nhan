# Báo cáo kiểm định mô hình — Cảnh báo sớm nợ cá nhân

Phiên bản mô hình: bộ quy tắc **5.1.0** · Ngày kiểm định: 16/12/2026 · Người làm: chủ dự án (Nguyễn Đức Huy Hoàng)

Báo cáo theo khung kiểm định mô hình (model validation) ở ngân hàng: mô hình làm gì, dựa trên giả định nào, được kiểm bằng cách nào, kết quả ra sao, còn rủi ro gì. Chi tiết nằm trong `SPEC.md` (đặc tả), `DECISIONS.md` (quyết định), `ISSUES.md` (lỗi), `JOURNAL.md` (thí nghiệm).

## 1. Tóm tắt

| Hạng mục | Kết luận |
| --- | --- |
| Tính đúng so với đặc tả | **Đạt.** Ba bản tính viết độc lập (oracle Python, sheet, engine web) khớp nhau trên toàn bộ ca kiểm thử |
| Độ mạnh của bộ kiểm thử | **Đạt có điều kiện.** Đã cấy lỗi để thử bộ ca; còn một biên R04 không kiểm được bằng dữ liệu (L26) |
| Căn cứ ngưỡng | **Hạn chế.** 2/14 ngưỡng theo luật, 3 có chuẩn tham chiếu nước ngoài, 9 là phán đoán chưa hiệu chỉnh |
| Dữ liệu | **Hạn chế.** Chưa có dữ liệu thật đủ lớn để hiệu chỉnh hay đo độ chính xác dự báo |
| Dùng được cho | Công cụ tham khảo, giáo dục tài chính cá nhân. **Không** dùng cho quyết định cho vay hay tư vấn |

## 2. Mô tả mô hình

**Mục đích:** cảnh báo người trẻ 18–30 tuổi trước khi các khoản nợ nhỏ (mua trước trả sau, thẻ tín dụng, app vay, trả góp, vay người quen) vượt sức trả của thu nhập.

**Loại mô hình:** bộ quy tắc tất định (rule-based), không phải mô hình thống kê. Không dự báo xác suất vỡ nợ.

**Đầu vào:** thu nhập tháng, ngày nhận lương, chi thiết yếu và tiền dự phòng (tùy chọn); mỗi khoản nợ: loại, bên cho vay, số tiền thực nhận, số kỳ, tiền mỗi kỳ, ngày đến hạn, mục đích, số kỳ đã trả, trễ hạn, kiểu trả; thẻ tín dụng: dư nợ, lãi sao kê, tiền trả mỗi tháng.

**Chỉ số chính:**
- DSR = tổng tiền phải trả trong tháng / thu nhập.
- APR thật = (1 + r)^12 − 1, với r giải từ phương trình dòng tiền (IRR) của từng khoản. Không dùng lãi danh nghĩa r × 12.
- Tỷ lệ dồn hạn: tiền đến hạn trong 7 ngày trước ngày lương / thu nhập.
- Thẻ: APR từ lãi sao kê, số tháng trả hết.
- Thử sốc: mức cảnh báo khi thu nhập giảm 5–100%, số tháng tiền dự phòng trụ được.

**Đầu ra:** 8 quy tắc đang áp dụng (R01–R05, R07–R09; R06 cần lịch sử, chưa áp dụng), mức Xanh / Vàng / Cam / Đỏ; mức chung là mức nặng nhất. Mọi kết quả ghi kèm phiên bản bộ quy tắc.

**Cá nhân hóa:** người dùng tự đặt ngưỡng trong khoảng cho phép; app luôn hiện song song mức theo ngưỡng gợi ý. Hai ngưỡng theo luật bị khóa.

## 3. Giả định và giản lược

| Giả định | Ảnh hưởng | Hướng sai lệch |
| --- | --- | --- |
| Mọi khoản trả theo tháng, kỳ đều nhau (trừ kiểu "trả lãi, gốc cuối kỳ") | Khoản gốc đều lãi giảm dần, ân hạn, góp ngày… bị tính gần đúng | Tùy khoản; đã ghi P20, tạm hoãn |
| Chu kỳ tháng coi là 30 ngày khi tính dồn hạn | Lương ngày 1, hạn ngày 31 → R05 không bật (L06) | **Báo thấp** ở biên tháng |
| Người dùng tự nhập, app không kiểm được số liệu thật | Nhập thiếu khoản hay nhập sai số → kết quả sai | Thường **báo thấp** (hay quên khoản) |
| Thu nhập ổn định hằng tháng | Người thu nhập không đều bị tính sai DSR (P16) | Tùy người |
| Thử sốc: trợ cấp thất nghiệp kéo dài vô hạn; chi thiết yếu trống tính là 0 | Số tháng trụ được | **Lạc quan**; app ghi rõ |
| Tính tiền bằng số thực dấu phẩy động, sai số so khớp 1e-6 | Sai lệch dưới 1 đồng, không đổi mức cảnh báo ở mọi ca đã kiểm | Không đáng kể cho mục đích cảnh báo; hệ thống ghi sổ thật phải dùng số nguyên hoặc decimal |

## 4. Phương pháp kiểm định

1. **Đặc tả trước, test trước.** Mọi công thức và quy tắc viết trong `SPEC.md` trước khi viết code. Ca kiểm thử chuẩn T01–T29 tính tay, viết trước code.
2. **Ba bản tính độc lập**, chỉ dùng chung file cấu hình `rules.json`:
   - Oracle Python (`oracle.py`): chuẩn đối chiếu.
   - Sheet Google Sheets: công thức bảng tính, APR bằng hàm `RATE()`. LibreOffice tính lại để so tự động.
   - Engine web (`web/engine.js`): do một phiên AI riêng viết **chỉ từ đặc tả**, không được đọc code oracle.
3. **Bộ đáp án chung** `golden.json`: oracle tính sẵn đáp án cho ca chuẩn, ca biên và ca thử sốc; engine phải khớp từng ca.
4. **Cấy lỗi (mutation testing):** cố ý sửa sai engine (đổi `>` thành `≥`, đổi cách làm tròn, đổi điều kiện biên) để xem bộ ca có bắt được không. Lỗi nào sống sót → thêm ca biên.
5. **Thử trên công cụ thật:** mỗi lần tải template lên Google Sheets thử tay vài ca (L21: LibreOffice và Google Sheets tính mảng khác nhau); web thử trên trình duyệt và điện thoại.
6. **Kiểm dữ liệu khảo sát:** tính lại 20 hồ sơ bằng oracle, so với mức ghi trên file.

## 5. Kết quả (chạy lại 16/12/2026)

| Kiểm tra | Kết quả |
| --- | --- |
| Oracle với ca chuẩn T01–T29, ca biên, hồi quy khảo sát | 64/64 test |
| Câu nhắn theo quy tắc × mức | 14/14 test |
| Đáp án `golden.json` khớp oracle hiện hành | Khớp |
| Engine web so với đáp án: ca chuẩn + ca biên + 200 người giả lập | **265/265** |
| Engine web, thử sốc thu nhập | **1499/1499** |
| Lưu / xuất / nhập dữ liệu | 7/7 |
| Sheet (LibreOffice) so với oracle | 264/264 (lần chạy 13/12/2026, bộ quy tắc 5.0.0; 5.1.0 không đổi công thức sheet) |
| Cấy lỗi vào engine (E15–E16) | 15 lỗi cấy; ban đầu 4 sống sót → thêm ca biên → còn 1 (biên R04 đúng 20%) |
| Cấy lỗi vào thử sốc (L35) | Ban đầu 1/4 sống sót, sau đó thêm 2 lỗi làm tròn số thực sống sót → thêm 3 ca biên → bắt hết |
| Khảo sát 20 hồ sơ | Oracle khớp nhãn mức 10/10 ở đợt 2; đợt 1 lộ lỗi L18 (R07 bị bỏ sót do so chuỗi) |

## 6. Lỗi phát hiện trong quá trình làm

35 lỗi ghi trong `ISSUES.md`: 13 mức cao (có thể báo Xanh sai cho người có rủi ro), 13 trung bình, 9 thấp. Nhóm lại:

| Nhóm | Ví dụ | Phát hiện bằng |
| --- | --- | --- |
| **Báo thấp rủi ro** | L01 dòng thiếu tên bị bỏ qua; L02 thu nhập trống ra Xanh; L18 giá trị lạ đi qua im lặng làm R07 không bật; L21 Google Sheets chặn nhầm mọi dòng; L34 khoản trả lãi gốc cuối kỳ bị tính như trả đều, APR 281,6% thay vì 493,6% | Đọc code, dữ liệu khảo sát, thử trên Google Sheets, chủ dự án thử với khoản thật |
| **Lỗ hổng kiểm thử** | L08 cả dự án chỉ có 1 `assert`; L26 golden không khóa các biên so sánh; L35 golden không khóa biên quỹ = 0 | Đọc code, cấy lỗi |
| **Đặc tả mơ hồ hoặc mâu thuẫn** | L25 chưa định nghĩa số tháng trả hết khi thẻ không bao giờ trả hết; L27 đặc tả và D12 mâu thuẫn về thẻ trong R02 | Engine viết độc lập không khớp oracle |
| **AI tự ý làm ngoài quy trình** | L15–L17 một công cụ AI tự sửa template, dùng lãi danh nghĩa thay lãi thật, vẫn ghi phiên bản cũ | So từng ô với template gốc |
| **Bảo mật** | L29 lệnh chạy máy chủ mở thư mục có dữ liệu khảo sát ra mạng LAN | Rà khi chạy thử |

Bài học chính: **phần lớn lỗi nghiêm trọng không phải lỗi công thức mà là lỗi ở biên và ở đầu vào** (dòng trống, giá trị lạ, kiểu trả chưa mô hình hóa). Kiểm chéo ba bản tính độc lập bắt được lỗi công thức; lỗi đầu vào chỉ lộ ra khi chạy với dữ liệu thật.

## 7. Hạn chế và rủi ro còn lại

1. **Ngưỡng chưa hiệu chỉnh.** 9/14 ngưỡng là phán đoán (bảng "Căn cứ ngưỡng" trong `SPEC.md`). Chưa có văn bản NHNN đặt trần DSR cho người vay tiêu dùng. Chưa đo được tỷ lệ báo nhầm / bỏ sót vì không có dữ liệu kết cục (ai thực sự trễ hạn).
2. **Dữ liệu khảo sát có dấu hiệu bất thường.** 20 hồ sơ do chủ dự án xác nhận là người thật (D05), nhưng có dấu hiệu được gom hoặc dựng lại bằng công cụ AI (L20, L22). Chỉ dùng để định hướng và làm ca kiểm thử, **không dùng để hiệu chỉnh ngưỡng**.
3. **Oracle và engine dùng cùng thuật toán giải IRR** (chia đôi). Hai bản viết độc lập nhưng cùng phương pháp nên có thể sai giống nhau ở ca khó. Sheet dùng `RATE()` (thuật toán khác) và khớp, làm giảm rủi ro này.
4. **Biên R04 đúng 20% không kiểm được bằng dữ liệu** (L26): không tạo được khoản có APR đúng bằng 20% với số tiền nguyên.
5. **Dồn hạn tính theo chu kỳ 30 ngày** (L06) có thể bỏ sót ở biên tháng.
6. **Mô hình chỉ hiểu hai kiểu trả.** Các kiểu khác (gốc đều lãi giảm dần, ân hạn, hụi/họ) bị tính gần đúng (P20, tạm hoãn theo D17).
7. **Câu chữ pháp lý (R04) chưa có người duyệt** (D14). Chấp nhận với bản tham khảo; phải duyệt trước khi kinh doanh.

## 8. Kết luận

Mô hình **tính đúng theo đặc tả**, được chứng minh bằng ba bản tính độc lập khớp nhau và bộ ca đã thử bằng cấy lỗi. Mô hình **chưa được hiệu chỉnh** với dữ liệu thật: mức cảnh báo phản ánh ngưỡng gợi ý có ghi nguồn, không phải xác suất rủi ro đo được. Phù hợp làm công cụ tham khảo cá nhân như đang công bố; không phù hợp cho quyết định tín dụng.

**Việc tiếp theo (D17):** dọn bảng việc chờ, CI tự chạy test, rà căn cứ ngưỡng, phân tích độ nhạy ngưỡng, rồi cập nhật báo cáo này.
