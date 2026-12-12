# Khảo sát V0 — 10 hồ sơ (11/12/2026)

**Nguồn:** `Canh_Bao_Som_No_Ca_Nhan_10_Ho_So_Ban_Sao.zip`. Chủ dự án xác nhận là người thật và chịu trách nhiệm về nguồn (D05). Chưa kiểm chứng độc lập: xem dấu hiệu bất thường ở L20.
**Ẩn danh:** S01–S10 theo thứ tự thư mục. Không lưu tên người.
**Mức cảnh báo:** tính lại bằng `oracle.py` (quy tắc 1.0.0); cột tự tính của sheet khớp oracle 10/10.

## 1. Kết quả mức cảnh báo

| Mã | Thu nhập | Số khoản | DSR | APR cao nhất | Dồn hạn | Quy tắc bật | Mức |
|---|---|---|---|---|---|---|---|
| S01 | 20tr | 2 | 13,9% | 15,4% | 0% | — | Xanh |
| S02 | 16tr | 2 | 15,5% | 14,3% | 0% | — | Xanh |
| S03 | 13tr | 5 | 22,8% | 62,2% | 0% | R02 V, R03 Đ, R04 V | **Đỏ** (tên file ghi "Vàng") |
| S04 | 22tr | 2 | 23,9% | 28,0% | 23,9% | R03 V, R05 V | Vàng |
| S05 | 15tr | 3 | 38,7% | 19,0% | 0% | R01 V | Vàng |
| S06 | 17,5tr | 2 | 17,0% | 42,8% | 0% | R03 V | Vàng |
| S07 | 14tr | 2 | 26,2% | 35,1% | 15,4% | R03 V, R04 V, R05 V, R08 Đ | Đỏ |
| S08 | 15tr | 3 | 58,0% | 45,4% | 0% | R01 Đ, R03 V, R04 V | Đỏ |
| S09 | 11,5tr | 3 | 35,3% | 58,7% | 0% | R01 V, R03 Đ, R04 V | Đỏ ⚠ R07 bị bỏ sót |
| S10 | 9,5tr | 3 | 52,4% | 655% | 42,1% | R01 Đ, R03 Đ, R04 Đ, R05 V, R07 Đ, R08 Đ | Đỏ |

Phân bố: Xanh 2 / Vàng 3 / Đỏ 5. Quy tắc bật nhiều nhất: R03 (7/10), R04 (5/10), R01 (4/10).

**⚠ S09 — lỗi L18 xuất hiện trên dữ liệu thật:** mục đích ghi "Trả nợ khoản khác" (giá trị ngoài danh mục), nên R07 không bật. Góp ý của S09 nói rõ "hụt tiền đóng ngân hàng nên phải vay thêm bên ngoài để bù vào" → đúng ra R07 Đỏ. Mức tổng vẫn Đỏ nhờ R03, nhưng lý do hiển thị thiếu.

## 2. Danh mục ngoài đặc tả (9/10 hồ sơ)

| Trường | Giá trị lạ | Số lần |
|---|---|---|
| Loại | Vay ngân hàng 5, Vay tiêu dùng 3, Vay cá nhân / người quen 1 | 9 |
| Bên cho vay | Ngân hàng 8, Ví điện tử / BNPL 5, Cá nhân / Người quen 1 | 14 |
| Mục đích | Học tập / Công việc 3, Y tế / Khẩn cấp 2, Kinh doanh nhỏ 1, Trả nợ khoản khác 1 | 7 |

→ Cần chốt P05 và sửa L18 (chặn giá trị lạ hoặc ánh xạ về nhóm) trước đợt khảo sát sau.

## 3. Góp ý (5 câu)

**C1 — Mức có đúng cảm nhận?** 10/10 "đúng". Không ai phản bác → có thể thiên lệch (người tham gia quen chủ dự án, hoặc câu hỏi gợi ý). Đợt sau nên hỏi thang 1–5 và có câu "mức nào bạn nghĩ đúng hơn?".

**C2/C3 — Khó nhập / không có chỗ nhập** (gộp vì trùng ý):

| Nhu cầu | Hồ sơ | Ánh xạ |
|---|---|---|
| Kỳ trả theo tuần / 14–15 ngày | S03, S10 | P06 |
| Vay trả lãi hằng tháng, gốc cuối kỳ | S09 | P07 |
| Dư nợ thẻ tín dụng biến động; ví trả sau trả 1 lần cuối tháng | S04, S03 | P08 |
| Phí phạt chậm trả | S07 | P09 |
| Phí một lần (phí chuyển đổi trả góp 0%, phí trừ lúc giải ngân) | S02, S03, S10 | **P10 (mới)** |

**C4 — Cảnh báo có ích nhất:** R01/DSR (S05, S08), R03 (S01, S06), R02 (S03), R04 (S10), R05 (S04), R07 (S09), R08 (S07). Mỗi quy tắc đang áp dụng đều được ít nhất 1 người nêu.

**C5 — Dùng hằng tháng?** Có 9, Có thể 1. Tính năng được hỏi thêm: nhắc lịch trước hạn/ngày sao kê (S02, S03, S07), kế hoạch tất toán/giảm nợ (S08, S10) → khớp lộ trình V2.

## 4. Kết luận

1. Công thức V0 đúng trên 10/10 hồ sơ; điểm yếu nằm ở **đầu vào** (danh mục lạ L18, phí một lần P10), không ở tính toán.
2. Ưu tiên trước đợt khảo sát sau: L18 → P05 → P10 (hướng dẫn "nhập số tiền thực nhận") → P06.
3. Cỡ mẫu 10, không ngẫu nhiên, nguồn chưa kiểm chứng: chỉ dùng để định hướng, không để hiệu chỉnh ngưỡng.
