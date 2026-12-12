# Khảo sát đợt 2 — 10 hồ sơ (12/12/2026)

**Nguồn:** thư mục `KhaoSat_Dot2_CanhBaoSomNoCaNhan_10_HoSo/`, template 3.0.1 (7 câu Góp ý). Chủ dự án xác nhận là người thật điền (12/12/2026), như D05. Dấu hiệu kỹ thuật bất thường của file đã ghi ở L22 (file dựng lại bằng công cụ, chưa từng được tính trên Sheets/Excel) — kết quả dùng để định hướng, không để hiệu chỉnh.
**Ẩn danh:** S11–S20 theo thứ tự thư mục (nối tiếp S01–S10 của V0). Không lưu tên người, nghề, tên khoản.
**Mức cảnh báo:** tính lại bằng `oracle.py` (quy tắc 3.0.1, dùng ngưỡng người dùng nhập). Sheet (LibreOffice tính lại) khớp oracle 10/10: mức tổng, mức theo ngưỡng gợi ý, 7 quy tắc × 2 bộ ngưỡng, lời nhắn. Nhãn mức trên tên file khớp 10/10.

## 1. Kết quả mức cảnh báo

| Mã | Thu nhập | Số khoản | DSR | APR cao nhất | Dồn hạn | Quy tắc bật (ngưỡng của người dùng) | Mức | Ngưỡng tự đặt |
|---|---|---|---|---|---|---|---|---|
| S11 | 6,5tr | 2 | 11,2% | 19,5% | 0% | — | Xanh | — |
| S12 | 22tr | 2 | 16,0% | 7,0% | 0% | — | Xanh | DSR 25/35/45% (siết) |
| S13 | 28tr | 3 | 31,8% | 16,0% | 22,6% | R01 V, R05 V | Vàng | — |
| S14 | 14tr | 6 | 22,5% | 19,4% | 0% | R02 V | Vàng | — |
| S15 | 16tr | 4 | 40,1% | 45,0% | 9,4% | R01 C, R03 C | Cam | — |
| S16 | 13tr | 6 | 34,5% | 25,8% | 28,3% | R01 V, R02 C, R03 V, R04 V, R05 C | Cam | — |
| S17 | 9,5tr | 4 | 53,5% | 54,7% | 21,9% | R01 Đ, R03 Đ, R04 V, R05 V, R08 Đ | Đỏ | — |
| S18 | 18tr | 5 | 54,1% | 81,2% | 8,8% | R01 Đ, R03 Đ, R04 V, R07 Đ | Đỏ | — |
| S19 | 12tr | 3 | 59,8% | 736% | 46,2% | R01 Đ, R03 Đ, R04 Đ, R05 C, R07 Đ, R08 Đ | Đỏ | — |
| S20 | 13,5tr | 3 | 33,9% | 30,9% | 0% | R03 V, R04 V (R01 Xanh; theo gợi ý: Vàng) | Vàng | DSR 35/45/55% (nới) |

Phân bố: Xanh 2 / Vàng 3 / Cam 2 / Đỏ 3. Mức theo ngưỡng gợi ý = mức theo ngưỡng người dùng ở cả 10 hồ sơ (S20 nới DSR nhưng R03/R04 vẫn giữ Vàng).
Không có lỗi nhập: mọi giá trị đúng danh mục `rules.json` (V0: 9/10 có giá trị lạ → D06 có hiệu quả, hoặc người điền được hỗ trợ).

## 2. Góp ý (7 câu)

**C1 — Mức có đúng cảm nhận?** 10/10 đúng. Như V0, không ai phản bác → vẫn có thể thiên lệch.

**C2 — Phân biệt Vàng/Cam/Đỏ?** 10/10 "Có" → mức Cam (D08) không gây rối.

**C3 — Sửa ngưỡng (dữ liệu cho P12):** 2/10 sửa, cả hai chỉ sửa nhóm DSR, cả hai nằm trong khoảng cho phép:
- S12 **siết** 25/35/45%: "muốn kỷ luật tài chính chặt hơn".
- S20 **nới** 35/45/55%: thu nhập ổn định + vợ/chồng gánh phần lớn chi phí → thực chất là **thu nhập hộ gia đình**, không phải ngưỡng sai. S20 nói cột "theo ngưỡng gợi ý" giúp "không bị chủ quan" → cơ chế D07 đạt mục đích.
- 8/10 giữ mặc định. Không ai chạm APR, dồn hạn, khoản nhỏ, ngưỡng luật.
→ P12: giữ khoảng hiện tại; chưa có ai chạm biên khoảng nên chưa có cơ sở nới/thu hẹp.

**C4 — Giọng lời nhắn:** Dễ chịu 5, Bình thường 4, "Rất hữu ích" 1; Phiền 0, Sến 0. Câu được trích là câu số 1 của R02 Vàng, R07 Đỏ, R08 Đỏ; dòng trợ giúp pháp lý/113 được S19 đánh giá "cực kỳ cần thiết". Không có câu bị chê.

**C5/C6 — Khó nhập / chưa có chỗ nhập** (gộp):

| Nhu cầu | Hồ sơ | Ánh xạ |
|---|---|---|
| Phí chuyển đổi / bảo hiểm khoản vay: nhập giá gốc hay số thực nhận? | S11, S12, S15 | P10 (V0 đã có S02, S03, S10) |
| Kỳ trả theo tuần / 10 ngày (app vay nóng) | S19 | P06 |
| Vay trả lãi định kỳ, gốc cuối kỳ | S16 | P07 |
| Dư nợ thẻ trả tối thiểu; phí rút tiền mặt/đáo hạn thẻ theo %; ví trả sau trả 1 lần kỳ sau, gộp nhiều đơn | S13, S18, S14 | P08 |
| Phí phạt + lãi phạt trễ hạn | S17 | P09 |
| "Kỳ đã trả" khi đang trễ: tính kỳ đang trễ không? | S17 | **P15 (mới)** — câu chữ, PATCH |
| Thu nhập không cố định ngày / nhiều nguồn (bán online, thu nhập phụ, hỗ trợ người thân) | S16, S20 | **P16 (mới)** |
| Phí tất toán trước hạn (để chọn khoản trả dứt điểm) | S15 | V2 (engine cân bằng nợ) |
| Tiết kiệm / quỹ dự phòng | S12 | Ngoài phạm vi V0; xem P13 |

**C7 — Dùng hằng tháng?** Có 8, Có thể 2 (S17, S20).

## 3. Kết luận

1. Công thức 3.0.1 đúng trên 10/10 hồ sơ, cả khi người dùng tự đặt ngưỡng; lời nhắn hiển thị đúng.
2. D07 + D08 được đón nhận: 10/10 phân biệt được 4 mức; người nới ngưỡng vẫn thấy mức gợi ý.
3. Điểm yếu vẫn ở **đầu vào**: P10 lặp lại ở 6/20 hồ sơ qua 2 đợt → ưu tiên cao nhất; tiếp theo P08 (5 lần), P06, P07, P09.
4. Cỡ mẫu 10, không ngẫu nhiên, file có dấu hiệu L22: chỉ để định hướng, không để hiệu chỉnh ngưỡng.
