# Đặc tả: Hệ thống cảnh báo sớm nợ cá nhân

Dec 12, 2026 · @Cậu sẽ là ai nghiên cứu về code, chủ  yếu là chatbot, trí tuệ nh

## Tổng quan

Hệ thống cảnh báo người dùng trước khi các khoản chi nhỏ tạo nghĩa vụ trả nợ vượt sức chịu đựng của thu nhập. Người dùng chỉ nhập những dòng chi rủi ro, không ghi mọi khoản chi tiêu. Đây là phiên bản cá nhân của hệ thống cảnh báo sớm (Early Warning System) mà ngân hàng dùng để phát hiện khoản vay sắp có vấn đề.

**Người dùng mục tiêu:** người đi làm và sinh viên 18–30 tuổi, có từ 1 khoản nợ tiêu dùng trở lên (mua trước trả sau, thẻ tín dụng, app vay, trả góp, vay người quen).

**Vấn đề:** người dùng chỉ nhìn số tiền trả từng tháng của từng khoản, không cộng tổng nghĩa vụ và không tính đủ phí. Họ phát hiện quá muộn, khi lương đã không đủ trả.

**Trong phạm vi MVP:**

- Nhập hồ sơ thu nhập và các khoản nghĩa vụ rủi ro
- Tính chỉ số rủi ro và lãi suất thật của từng khoản
- Bộ 9 quy tắc cảnh báo (R01–R09, R06 chờ V3), bốn mức Xanh / Vàng / Cam / Đỏ (Cam từ 3.0.0, D08)
- Ngưỡng cá nhân hóa: người dùng tự đặt trong khoảng cho phép, trừ ngưỡng theo luật; luôn hiện song song mức theo ngưỡng gợi ý (D07)
- Thẻ tín dụng dư nợ quay vòng, tính lãi thật từ tiền lãi sao kê (D12)
- Kiểm tra trước khi mua ("nếu thêm khoản này thì sao")
- Lịch đến hạn 30 ngày và đánh dấu đã trả / trễ

**Ngoài phạm vi MVP:** đăng nhập, lưu dữ liệu lên máy chủ, kết nối ngân hàng, đọc tin nhắn tự động, giới thiệu khoản vay, thương lượng nợ thay người dùng, mô hình chấm điểm tín dụng.

## Flow chính

&#91;embedded content: flow chính · 6 bước, 2 nhánh\]

Người dùng chỉ thao tác ở bước 1, 2 và hai nhánh bên; mọi cảnh báo sinh ra từ bước 3 và 4. Nhánh kiểm tra trước khi mua chạy cùng phép tính nhưng không lưu dữ liệu.

## Mô hình dữ liệu

Hệ thống có 5 thực thể. Người dùng chỉ nhập Hồ sơ, Khoản nghĩa vụ và Thẻ tín dụng; Lịch trả và Cảnh báo do hệ thống sinh ra.

**Hồ sơ** (nhập một lần, sửa được)

| Trường | Kiểu | Bắt buộc | Ghi chú |
| --- | --- | --- | --- |
| thu\_nhap\_thang | số (VND) | Có | Thu nhập thực nhận sau thuế, bảo hiểm |
| ngay\_nhan\_luong | số 1–31 | Có | Dùng cho cảnh báo dồn hạn |
| chi\_thiet\_yeu | số (VND) | Không | Nhà, ăn, đi lại; nếu có thì tính thêm chỉ số dư sau nghĩa vụ |
| tien\_du\_phong | số (VND) ≥ 0 | Không, mặc định 0 | Tiền tiết kiệm/dự phòng hiện có; dùng cho thử sốc thu nhập (D16, từ 5.1.0) |
| nguong\_nguoi\_dung | bộ ngưỡng | Không, mặc định = gợi ý | Tự đặt trong khoảng cho phép, trừ ngưỡng theo luật (D07); xem "Ngưỡng người dùng tự đặt" |

**Khoản nghĩa vụ** (mỗi dòng chi rủi ro một bản ghi)

| Trường | Kiểu | Bắt buộc | Ghi chú |
| --- | --- | --- | --- |
| id | chuỗi | Hệ thống sinh |  |
| loai | danh mục | Có | mua\_truoc\_tra\_sau, the\_tin\_dung, app\_vay, tra\_gop, vay\_nguoi\_quen, vay\_ngan\_hang, vay\_tieu\_dung, khac |
| ben\_cho\_vay | danh mục | Có | ngan\_hang, to\_chuc\_tin\_dung, vi\_dien\_tu\_bnpl, ca\_nhan, khong\_ro |
| ten | chuỗi | Có | Ví dụ "Tai nghe trả góp Shopee" |
| so\_tien\_nhan | số (VND) | Có | Số tiền thực nhận hoặc giá trị món hàng, **đã trừ mọi phí trả một lần** (phí chuyển đổi trả góp, bảo hiểm khoản vay, phí giải ngân). Phí đã nằm trong tiền mỗi kỳ thì không trừ lại (D10, từ 3.0.2) |
| so\_ky | số nguyên | Có | 1 nếu trả một lần |
| tien\_moi\_ky | số (VND) | Có | Trả đều: tổng phải trả mỗi kỳ, đã gồm gốc, lãi, phí. Trả lãi, gốc cuối kỳ: tiền lãi (và phí) mỗi kỳ, **không** gồm gốc |
| kieu\_tra | danh mục | Không, mặc định "Trả đều" | "Trả đều" (mỗi kỳ trả cả gốc lẫn lãi) hoặc "Trả lãi, gốc cuối kỳ" (mỗi kỳ chỉ trả lãi, kỳ cuối trả thêm toàn bộ gốc) (D15, từ 5.0.0) |
| ngay\_bat\_dau | ngày | Có | Kỳ đầu tiên |
| ngay\_den\_han | số 1–31 | Có | Ngày đến hạn hằng tháng |
| muc\_dich | danh mục | Có | mua\_sam, sinh\_hoat, khan\_cap, hoc\_tap\_cong\_viec, kinh\_doanh\_nho, tra\_khoan\_khac |
| ky\_da\_tra | số nguyên | Hệ thống cập nhật | Số kỳ đã đóng đủ tiền; kỳ đang trễ không tính (D11, từ 3.0.3) |
| trang\_thai | danh mục | Hệ thống cập nhật | dang\_tra, da\_xong, tre\_han |

**Danh mục, nhóm và đồng nghĩa (D06, quy tắc 2.0.0).** Danh sách giá trị nằm trong `rules.json` (`danh_muc`). Giá trị **ngoài danh mục bị chặn** ("Kiểm tra lại dữ liệu"), không được đi qua im lặng (L18). Quy tắc tham chiếu **nhóm** (`nhom`):

- `tctd` = {ngan\_hang, to\_chuc\_tin\_dung}: miễn R04 (không áp trần 20%).
- vi\_dien\_tu\_bnpl **không** thuộc nhóm tctd: chưa xác định được bên cấp tín dụng thật sau ví, nên xử lý thận trọng (R04 vẫn xét).
- `vay_tra_no` = {tra\_khoan\_khac}: R07. `tre_han` = {Có}: R08.
- `goc_cuoi_ky` = {Trả lãi, gốc cuối kỳ}: công thức 8 (D15). kieu\_tra trống = Trả đều (dữ liệu cũ vẫn hợp lệ).

Bảng `dong_nghia` chỉ dùng khi **nhập dữ liệu từ nguồn ngoài** (khảo sát, file cũ): ánh xạ một chiều về giá trị chuẩn, ví dụ "Trả nợ khoản khác" → tra\_khoan\_khac, "Y tế / Khẩn cấp" → khan\_cap. Công cụ tính không tự đoán đồng nghĩa.

**Thẻ tín dụng dư nợ quay vòng** (D12, từ 4.0.0; mỗi thẻ một dòng ở sheet riêng)

| Trường | Kiểu | Bắt buộc | Ghi chú |
| --- | --- | --- | --- |
| the\_ten | chuỗi | Không | Ví dụ "Thẻ VISA ngân hàng A" |
| du\_no\_sao\_ke | số VND > 0 | Có | Dư nợ trên sao kê gần nhất |
| tien\_lai\_sao\_ke | số VND ≥ 0 | Không, mặc định 0 | Tiền lãi tính trên sao kê gần nhất; phải nhỏ hơn dư nợ |
| tra\_moi\_thang | số VND > 0 | Có | Số tiền định trả mỗi tháng (chỉ trả tối thiểu thì nhập số tối thiểu) |
| the\_ngay\_den\_han | số 1–31 | Có | Ngày đến hạn thanh toán |
| the\_tre\_han | Có / Không | Không, mặc định Không | R08 |

**Lịch trả** (sinh tự động từ mỗi khoản): khoan\_id, ky\_so, ngay\_den\_han, so\_tien, trang\_thai (chua\_den, da\_tra, tre).

**Cảnh báo** (sinh mỗi lần tính lại): ma\_quy\_tac, muc (xanh / vang / cam / do), thong\_diep, hanh\_dong\_goi\_y, khoan\_lien\_quan, thoi\_diem.

## Danh mục biến và cách mở rộng

Mọi biến phải có tên trong danh mục này **trước** khi được dùng trong sheet, engine hay oracle. Thêm nhánh nghiệp vụ mới (ví dụ: cầm đồ, dư nợ thẻ xoay vòng, vay mua xe) thì đăng ký biến mới vào đây, không sửa biến cũ.

**Danh mục biến** (Nguồn: Nhập = người dùng nhập; Tính = hệ thống tính; Cấu hình = `rules.json`)

| Biến | Nguồn | Kiểu | Bắt buộc / mặc định | Dùng bởi | Từ phiên bản |
| --- | --- | --- | --- | --- | --- |
| thu\_nhap\_thang | Nhập | số VND > 0 | Có | DSR, R01, R02, R05 | V0 |
| ngay\_nhan\_luong | Nhập | số 1–31 | Có | Dồn hạn, R05 | V0 |
| chi\_thiet\_yeu | Nhập | số VND ≥ 0 | Không | Dư sau nghĩa vụ, thử sốc (công thức 9) | V0 |
| tien\_du\_phong | Nhập | số VND ≥ 0 | Không, mặc định 0 | Thử sốc: số tháng trụ được (công thức 9) | 5.1.0 |
| muc\_soc | Nhập ở màn thử, **không lưu** | tỷ lệ trong `thu_soc.khoang` (5–100%) | Có khi thử | Thử sốc | 5.1.0 |
| thu\_soc.goi\_y, thu\_soc.khoang | Cấu hình | danh sách tỷ lệ; khoảng | 20%, 40%, 100%; 5–100% | Nút mức sốc gợi ý, kiểm muc\_soc (D16) | 5.1.0 |
| thu\_nhap\_soc, du\_thang\_dau, thang\_tru\_duoc | Tính | số VND; số nguyên tháng hoặc ∞ | — | Thử sốc (công thức 9) | 5.1.0 |
| loai | Nhập | danh mục | Có | Hiển thị, nhóm | V0 |
| ben\_cho\_vay | Nhập | danh mục | Có | R04 | V0 |
| ten | Nhập | chuỗi | Có | Hiển thị | V0 |
| so\_tien\_nhan | Nhập | số VND > 0 | Có | APR, chi phí vay | V0 |
| so\_ky | Nhập | số nguyên 1–120 | Có | APR, khoản đang mở | V0 |
| tien\_moi\_ky | Nhập | số VND > 0 | Có | M, APR, R02, R05 | V0 |
| kieu\_tra | Nhập | danh mục `kieu_tra` | Không, mặc định Trả đều | APR, chi phí vay, còn phải trả, tiền kỳ tới (công thức 8) | 5.0.0 |
| tien\_ky\_toi | Tính | số VND | — | M, R01, R02, R05 (thay tien\_moi\_ky; trả đều thì bằng nhau) | 5.0.0 |
| ngay\_den\_han | Nhập | số 1–31 | Có | Dồn hạn, R05 | V0 |
| muc\_dich | Nhập | danh mục | Có | R07 | V0 |
| ky\_da\_tra | Nhập (V0) / Tính (V1) | số nguyên 0–so\_ky | Có, mặc định 0 | Khoản đang mở, còn phải trả | V0 |
| dang\_tre\_han | Nhập | Có / Không | Có, mặc định Không | R08 | V0 |
| ngay\_bat\_dau | Nhập | ngày | Có | Lịch trả, R01 tháng tới | V1 |
| M, DSR, APR, chi\_phi\_vay, ty\_le\_don\_han, du\_sau\_nghia\_vu | Tính | số | — | R01–R05 | V0 |
| thang\_het\_no | Tính | tháng | — | Hiển thị | V1 |
| Các ngưỡng R01–R05 | Cấu hình | số | Theo `rules.json` | R01–R05 | V0 |
| dsr\_cam, apr\_cam, don\_han\_cam | Cấu hình | số | 40%, 35%, 25% | R01, R03, R05 mức Cam (D08) | 3.0.0 |
| apr\_tran\_dan\_su | Cấu hình, **khóa** | số | 20% | R04 Vàng (tách khỏi apr\_vang; từ 3.0.0 apr\_vang chỉ dùng cho R03) | 3.0.0 |
| the\_ten, du\_no\_sao\_ke, tien\_lai\_sao\_ke, tra\_moi\_thang, the\_ngay\_den\_han, the\_tre\_han | Nhập | xem bảng "Thẻ tín dụng" | xem bảng | M, R01, R03, R05, R08, R09 | 4.0.0 |
| lai\_thang\_the, apr\_the, so\_thang\_tra\_het | Tính | số; so\_thang = ∞ khi trả ≤ tiền lãi | — | R03, R09 | 4.0.0 |
| the\_so\_thang\_vang | Cấu hình | số nguyên tháng | 24, khoảng 12–60 | R09 Vàng | 4.0.0 |
| nguong\_nguoi\_dung | Nhập | bộ ngưỡng, mỗi giá trị trong `khoang` của `rules.json` | Không, mặc định = gợi ý | Mọi quy tắc; luôn tính song song mức theo gợi ý (D07) | 3.0.0 |

**Quy tắc mở rộng** (để thêm nhánh mới mà không phải làm lại):

1. **Biến mới luôn tùy chọn hoặc có mặc định.** Dữ liệu cũ thiếu biến mới vẫn hợp lệ, vẫn tính được.
2. **Không đổi nghĩa, không đổi tên biến cũ.** Cần nghĩa khác thì thêm biến mới, đánh dấu biến cũ "ngừng dùng từ phiên bản X".
3. **Dữ liệu xuất JSON có `phien_ban_du_lieu`.** Khi nhập file cũ, hệ thống điền mặc định cho biến mới (chuyển đổi một chiều, có test).
4. **Quy tắc tham chiếu nhóm, không liệt kê từng giá trị.** Ví dụ R04 dùng "không phải TCTD" thay vì liệt kê "Cá nhân, Không rõ". Thêm giá trị danh mục mới thì quy tắc cũ vẫn chạy; giá trị chưa biết xử lý theo hướng thận trọng (coi là rủi ro cao hơn).
5. **Nhánh nghiệp vụ mới = 4 bước**, mỗi bước một quyết định trong `DECISIONS.md`:
   1. Thêm giá trị danh mục (ví dụ `loai = cam_do`) và biến riêng nếu cần (ví dụ `gia_tri_tai_san`) vào danh mục biến.
   2. Thêm chỉ số mới nếu cần (một hàm, có test).
   3. Thêm quy tắc mới vào `rules.json` (tăng MAJOR) hoặc chỉnh quy tắc cũ (tăng MINOR).
   4. Thêm ca kiểm thử cho nhánh mới và ca hồi quy chứng minh nhánh cũ không đổi.

## Công thức chỉ số

Mọi cảnh báo dựa trên chỉ số 1–8 dưới đây (chỉ số 9 chỉ dùng cho màn thử sốc, không sinh cảnh báo), tính lại mỗi khi người dùng thêm, sửa hoặc đánh dấu trả một khoản.

**1. Nghĩa vụ tháng** của tháng t: tổng tiền đến hạn trong tháng t của mọi khoản đang trả.

```latex
M_t = \sum_{i} \text{tien\_moi\_ky}_i \cdot \mathbb{1}[\text{khoản } i \text{ có kỳ đến hạn trong tháng } t]
```

**2. Tỷ lệ nghĩa vụ trên thu nhập (DSR):** chỉ số cốt lõi, ngân hàng cũng dùng khi thẩm định.

```latex
DSR_t = \frac{M_t}{\text{thu\_nhap\_thang}}
```

**3. Lãi suất thật năm (APR hiệu dụng)** của từng khoản: tìm lãi kỳ r sao cho giá trị hiện tại các lần trả bằng số tiền nhận, rồi quy ra năm.

```latex
\text{so\_tien\_nhan} = \sum_{k=1}^{n} \frac{\text{tien\_moi\_ky}}{(1+r)^k}, \qquad APR = (1+r)^{12} - 1
```

Nếu tien\_moi\_ky × so\_ky = so\_tien\_nhan thì APR = 0, không giải; nếu nhỏ hơn thì dữ liệu không hợp lệ và bị chặn khi nhập (ca T11). Giải r bằng phương pháp số (chia đôi hoặc Brent), kỳ tính theo tháng. Ví dụ: nhận 1,2 triệu, trả 6 kỳ mỗi kỳ 230 nghìn (200 nghìn gốc + 30 nghìn phí) cho APR khoảng 62,8%/năm. so\_tien\_nhan phải là số đã trừ phí trả một lần (D10), nếu không APR bị tính thấp (ca T13).

**4. Tổng chi phí vay** = tien\_moi\_ky × so\_ky − so\_tien\_nhan.

**5. Dồn hạn:** tổng tiền đến hạn trong 7 ngày trước ngày nhận lương, chia cho thu nhập tháng.

**6. Tháng hết nợ:** tháng muộn nhất trong các kỳ còn lại của mọi khoản đang trả.

**7. Thẻ tín dụng dư nợ (D12, từ 4.0.0).** Với dư nợ B, tiền lãi sao kê L, trả mỗi tháng P:

```latex
i = \frac{L}{B}, \qquad APR_{the} = (1+i)^{12} - 1, \qquad
so\_thang = \begin{cases} \lceil B/P \rceil & L = 0 \\ \left\lceil \dfrac{-\ln(1 - L/P)}{\ln(1+i)} \right\rceil & 0 < L < P \\ \infty & P \le L \end{cases}
```

Thẻ đang mở = dòng hợp lệ có dư nợ > 0. Tiền trả/tháng cộng vào M và dồn hạn; APR\_the vào lãi cao nhất; số khoản đang mở (so\_khoan\_mo) tính cả thẻ. Thẻ **không** tính vào R02 khoản nhỏ, R04, R07 (D12). Số tháng trả hết chung (so\_thang, dùng cho R09 và lời nhắn) = số tháng lớn nhất trong các thẻ; **∞ nếu có thẻ trả ≤ tiền lãi** (ghi `null` trong JSON); 0 khi không có thẻ. Kiểm tra nhập: dư nợ > 0, 0 ≤ tiền lãi < dư nợ, trả > 0, ngày 1–31, trễ hạn trong danh mục; sai → chặn (như T11). Giản lược: coi lãi sao kê gần nhất là cố định; V2 mô phỏng dòng tiền thật.

**8. Khoản trả lãi, gốc cuối kỳ (D15, từ 5.0.0).** Kiểu vay hay gặp khi vay người quen hoặc vay ngoài: mỗi kỳ chỉ trả tiền lãi I = tien\_moi\_ky, kỳ cuối trả thêm toàn bộ gốc. Gốc phải trả cuối kỳ = so\_tien\_nhan = P. Dòng tiền giải như công thức 3:

```latex
P = \sum_{k=1}^{n} \frac{I}{(1+r)^k} + \frac{P}{(1+r)^n} \;\Rightarrow\; r = \frac{I}{P}, \qquad APR = \left(1+\frac{I}{P}\right)^{12} - 1
```

- Không áp kiểm tra T11 (n × I < P là hợp lệ, vì gốc trả riêng); vẫn chặn I ≤ 0 như mọi khoản.
- Chi phí vay = n × I. Còn phải trả = (n − ky\_da\_tra) × I + P khi khoản còn mở.
- **Tiền kỳ tới** (tien\_ky\_toi) = I + P nếu chỉ còn đúng 1 kỳ (n − ky\_da\_tra = 1), ngược lại I. Trả đều: tien\_ky\_toi = tien\_moi\_ky. Mọi chỗ dùng tiền phải trả trong tháng (M, DSR, R01, R02 khoản nhỏ, R05 dồn hạn) dùng tien\_ky\_toi.
- Nhập khoản này là "Trả đều" thì APR bị tính thấp (ví dụ T18: 281,6% thay vì 493,6%/năm), nên form phải hỏi kiểu trả.
- Giản lược: coi gốc trả cuối = số tiền thực nhận. Vay bị trừ trước ("vay 10 nhận 8") thì APR vẫn bị tính thấp (P19).

**9. Thử sốc thu nhập (D16, từ 5.1.0).** Xem thử, không lưu, không đổi mức cảnh báo chung. Ký hiệu: s = muc\_soc; Y = thu\_nhap\_thang; C = chi\_thiet\_yeu (trống = 0); Q₀ = tien\_du\_phong (trống = 0).

- **Kiểm tra:** dữ liệu phải qua `validate` như thường; s ngoài `thu_soc.khoang` (5–100%) → chặn ("Mức sốc phải trong khoảng 5–100%"); tien\_du\_phong < 0 → chặn như T11.
- **Thu nhập sau sốc:** Y\_s = Y × (1 − s).
- **Mức sau sốc:** s < 1 → chạy lại toàn bộ R01–R09 (cả hai bộ ngưỡng) với thu nhập Y\_s, các dữ liệu khác giữ nguyên. s = 1 → không tính mức (không có thu nhập để chia).
- **Tiền phải trả tháng t** (t = 1, 2, …), N\_t = tổng các phần sau:
  - Khoản đang mở, còn r = so\_ky − ky\_da\_tra kỳ: tien\_moi\_ky nếu t ≤ r. Thêm so\_tien\_nhan nếu kiểu trả gốc cuối kỳ và t = r (công thức 8).
  - Thẻ đang mở (dư nợ > 0): tra\_moi\_thang nếu t ≤ so\_thang của thẻ (công thức 7; ∞ thì mọi t).
  - Vì vậy N₁ = M.
- **Quỹ:** Q\_t = Q\_{t−1} + Y\_s − C − N\_t. Dư tháng đầu: du\_thang\_dau = Y\_s − C − N₁.
- **Số tháng trụ được** (thang\_tru\_duoc) = số tháng liên tiếp từ t = 1 có Q\_t ≥ 0; dừng ở tháng đầu tiên Q\_t < 0 (coi âm khi Q\_t < −1e-6).
  - Gọi H = số tháng lớn nhất trong r của các khoản đang mở và so\_thang hữu hạn của các thẻ (0 nếu không có).
  - Sau tháng H, mỗi tháng chỉ còn D = tổng tra\_moi\_thang của các thẻ có so\_thang = ∞, nên dư mỗi tháng d = Y\_s − C − D không đổi.
  - Nếu Q\_t ≥ 0 với mọi t ≤ H: d ≥ 0 → thang\_tru\_duoc = ∞ (`null` trong JSON); d < 0 → thang\_tru\_duoc = H + ⌊Q\_H / (−d) + 1e-9⌋.
- **Mức sốc gợi ý** (`thu_soc.goi_y`; người dùng chọn số khác được, trong khoảng):
  - 20%: mất thu nhập phụ hoặc thưởng. Chưa có nguồn, chỉ là gợi ý.
  - 40%: thất nghiệp có trợ cấp. Trợ cấp = 60% bình quân lương đóng bảo hiểm thất nghiệp, theo Điều 39 Luật Việc làm 74/2025/QH15.
  - 100%: mất hẳn thu nhập.
- **Giản lược:**
  - Trợ cấp thất nghiệp có hạn 3–12 tháng, nhưng mô hình coi là kéo dài.
  - Khoản đang trễ hạn không mô hình phần nợ trễ.
  - Tháng cuối của thẻ vẫn tính trả đủ tra\_moi\_thang, nên kết quả thận trọng.
  - C trống tính là 0, nên kết quả lạc quan; app phải nói rõ điều này.
  - V2 thay bằng bộ mô phỏng dòng tiền đầy đủ.

Chỉ số phụ khi có chi\_thiet\_yeu: **dư sau nghĩa vụ** = thu\_nhap\_thang − chi\_thiet\_yeu − M\_t; âm nghĩa là thiếu tiền trong tháng t.

## Bộ quy tắc cảnh báo

Chín quy tắc (R01–R09, từ 4.0.0) chạy sau mỗi thay đổi; mức tổng của người dùng là mức nặng nhất trong các cảnh báo đang bật (Xanh < Vàng < Cam < Đỏ). Mỗi cảnh báo luôn kèm một câu giải thích và đúng một việc nên làm.

| Mã | Tên | Điều kiện bật | Mức | Thông điệp mẫu | Việc nên làm |
| --- | --- | --- | --- | --- | --- |
| R01 | Gánh nặng nghĩa vụ | DSR tháng này hoặc tháng tới ≥ dsr\_vang (30%); ≥ dsr\_cam (40%); ≥ dsr\_do (50%) (V0 chưa có lịch trả nên chỉ xét tháng này, M = tổng tien\_ky\_toi các khoản đang trả, kể cả thẻ; từ 5.0.0 khoản gốc cuối kỳ còn 1 kỳ tính cả gốc, công thức 8) | Vàng; Cam; Đỏ | "Tháng 1 bạn phải trả 5,1 triệu, bằng 34% thu nhập." | Không thêm khoản mới đến khi DSR dưới ngưỡng vàng |
| R02 | Tích tiểu thành đại | Từ 5 khoản đang trả có tiền mỗi kỳ dưới 1 triệu, hoặc tổng phải trả còn lại của chúng ≥ 1 tháng thu nhập; Cam khi đủ cả hai điều kiện | Vàng; Cam | "8 khoản nhỏ = 3,4 triệu/tháng, 41 triệu trong 12 tháng." | Xem danh sách khoản nhỏ, ngừng mua trả góp món dưới 1 triệu |
| R03 | Lãi suất thật cao | APR ≥ 20%/năm; APR ≥ 35%/năm; APR ≥ 50%/năm (xét cả thẻ) | Vàng; Cam; Đỏ | "Phí 30 nghìn/kỳ đưa lãi thật lên khoảng 63%/năm." | Ưu tiên trả khoản này trước |
| R04 | Dấu hiệu lãi vượt luật | ben\_cho\_vay không thuộc nhóm tctd (ca\_nhan, khong\_ro, vi\_dien\_tu\_bnpl) và APR > apr\_tran\_dan\_su (20%/năm, khóa); APR ≥ 100%/năm với mọi bên cho vay không phải tổ chức tín dụng | Vàng; Đỏ | "Lãi khoản này vượt mức trần cho vay dân sự 20%/năm." | Đọc hướng dẫn quyền của người vay; bị đe dọa thì báo công an |
| R05 | Dồn hạn trước lương | Tiền đến hạn trong 7 ngày trước ngày lương ≥ 15% thu nhập; ≥ 25% | Vàng; Cam | "3 khoản đến hạn ngày 2–5, lương về ngày 10." | Đặt nhắc hoặc xin đổi ngày đến hạn |
| R06 | Xu hướng tăng (chưa áp dụng ở V0, cần lịch sử) | M\_t tăng 3 tháng liên tiếp, hoặc số khoản đang trả tăng 3 tháng liên tiếp | Vàng | "Nghĩa vụ tăng 3 tháng liền: 2,1 → 2,9 → 3,6 triệu." | Đặt giới hạn số khoản trả góp đồng thời |
| R07 | Vay để trả nợ | Có khoản đang trả với muc\_dich thuộc nhóm vay\_tra\_no | Đỏ | "Vay khoản mới để trả khoản cũ là dấu hiệu nợ chồng nợ." | Liệt kê toàn bộ nợ, lập lộ trình trả thay vì vay thêm |
| R08 | Trễ hạn | Có kỳ trạng thái tre (kể cả thẻ tín dụng, D12) | Đỏ | "Khoản X đã trễ 5 ngày, có thể phát sinh phí phạt và lãi quá hạn." | Liên hệ bên cho vay ngay hôm nay |
| R09 | Bẫy trả tối thiểu (D12, từ 4.0.0) | Thẻ tín dụng đang mở có tra\_moi\_thang ≤ tiền lãi sao kê → Đỏ; số tháng trả hết lâu nhất > the\_so\_thang\_vang (24) → Vàng | Vàng; Đỏ | "Với mức trả hiện tại, thẻ cần khoảng 29 tháng mới hết nợ." | Tăng số tiền trả mỗi tháng, ngừng tiêu thêm bằng thẻ |

R04 dựa trên mức trần lãi suất 20%/năm của Bộ luật Dân sự 2015 (Điều 468) và ngưỡng 5 lần mức trần của tội cho vay lãi nặng (Bộ luật Hình sự, Điều 201). Tổ chức tín dụng và công ty tài chính không bị áp mức trần 20%, nên R04 không bật với các bên này.

### Căn cứ ngưỡng (P14, tra 12/12/2026)

Mức căn cứ: **Luật** · **Chuẩn tham chiếu** (có nguồn nhưng khác bối cảnh) · **Phán đoán** (chưa có nguồn, chờ hiệu chỉnh V3). Chỉ ngưỡng **Luật** bị khóa (D07); mọi ngưỡng còn lại là gợi ý, người dùng chỉnh trong khoảng cho phép.

| Ngưỡng | Giá trị | Mức căn cứ | Người dùng | Nguồn / ghi chú |
| --- | --- | --- | --- | --- |
| apr\_tran\_dan\_su — R04 (ngoài TCTD) | 20%/năm | Luật | **Khóa** | Điều 468 BLDS 2015 — trần lãi vay dân sự; TCTD được miễn |
| apr\_vang — R03 (mọi bên) | 20%/năm | Chuẩn tham chiếu | Gợi ý, chỉnh được | Mượn mốc trần dân sự làm mốc "lãi cao"; TCTD không bị trần này. Từ 3.0.0 tách khỏi ngưỡng R04 (`apr_tran_dan_su`) |
| apr\_do\_ngoai\_tctd (R04) | 100%/năm | Luật | **Khóa** | Điều 201 BLHS — ≥ 5 lần trần là ngưỡng hình sự |
| dsr\_cam | 40% | Phán đoán | Gợi ý, chỉnh được | D08: giữa Vàng và Đỏ |
| dsr\_do | 50% | Chuẩn tham chiếu | Gợi ý, chỉnh được | ECB Macroprudential Bulletin 06/2025: trần DSTI 50% phổ biến trong biện pháp vĩ mô khu vực euro — áp cho vay **nhà + mọi khoản nợ**, không riêng nợ tiêu dùng |
| dsr\_vang | 30% | Chuẩn tham chiếu (yếu) | Gợi ý, chỉnh được | CFPB (Mỹ) từng dùng DTI 43% cho vay nhà, đã bỏ năm 2020. Quy tắc 20/10 (tư vấn tài chính cá nhân, không phải luật): trả nợ tiêu dùng ≤ 10% thu nhập ròng. Vì M của ta **chỉ gồm nợ tiêu dùng**, 30% có thể lỏng — cân nhắc khi chốt P12 |
| apr\_cam | 35%/năm | Phán đoán | Gợi ý, chỉnh được | D08: giữa 20% và 50% |
| apr\_do | 50%/năm | Phán đoán | Gợi ý, chỉnh được | Nằm giữa 20% (trần dân sự) và 100% (ngưỡng hình sự); chưa có nguồn |
| don\_han\_vang, don\_han\_so\_ngay | 15%, 7 ngày | Phán đoán | Gợi ý, chỉnh được | Chưa có nguồn |
| don\_han\_cam | 25% | Phán đoán | Gợi ý, chỉnh được | D08 |
| khoan\_nho\_tien\_ky, khoan\_nho\_so\_khoan | 1 triệu, 5 khoản | Phán đoán | Gợi ý, chỉnh được | Chưa có nguồn; cần dữ liệu BNPL thật |
| the\_so\_thang\_vang (R09) | 24 tháng | Phán đoán | Gợi ý, chỉnh được | D12; chưa có nguồn |

Chưa tìm thấy văn bản NHNN đặt trần DSR cho người vay tiêu dùng (chỉ có chỉ tiêu an toàn của ngân hàng như LDR). Nghiên cứu IMF (WP 2019, dữ liệu Romania) cho thấy quan hệ DSTI–vỡ nợ phi tuyến, có điểm gãy — ủng hộ việc dùng ngưỡng, nhưng không cho con số dùng được cho Việt Nam.

### Ngưỡng người dùng tự đặt (D07, P12 — từ 3.0.0)

- Ngưỡng khóa (`khoa` trong `rules.json`): apr\_tran\_dan\_su 20%, apr\_do\_ngoai\_tctd 100%. Sửa → bị chặn.
- Ngưỡng còn lại: người dùng đặt trong khoảng cho phép; ngoài khoảng hoặc sai thứ tự (Vàng < Cam < Đỏ, chặt) → bị chặn, sheet báo "Kiểm tra lại ngưỡng".
- Luôn tính hai bộ mức: theo ngưỡng của người dùng và theo ngưỡng gợi ý. Khi khác gợi ý, ghi "Đang dùng ngưỡng tự đặt".

| Ngưỡng | Gợi ý | Khoảng cho phép |
| --- | --- | --- |
| dsr\_vang / dsr\_cam / dsr\_do | 30% / 40% / 50% | 10–40% / 20–50% / 30–60% |
| apr\_vang / apr\_cam / apr\_do (R03) | 20% / 35% / 50% | 10–30% / 20–50% / 30–100% |
| don\_han\_vang / don\_han\_cam | 15% / 25% | 5–30% / 10–40% |
| don\_han\_so\_ngay | 7 ngày | 3–10 ngày |
| khoan\_nho\_tien\_ky | 1 triệu | 0,3–2 triệu |
| khoan\_nho\_so\_khoan | 5 | 3–10 |
| the\_so\_thang\_vang | 24 tháng | 12–60 tháng |

Khoảng là **phán đoán** (đề xuất 12/12/2026): đủ rộng cho khác biệt thu nhập, đủ hẹp để không "tắt" được cảnh báo (DSR Đỏ tối đa 60%, lãi Đỏ tối đa 100%). Khảo sát đợt 2: 2/10 người sửa ngưỡng DSR, cả hai trong khoảng.

### Câu nhắn theo mức (P11, D09 — từ 3.0.1)

- Mỗi ô **quy tắc × mức** có ≥ 3 câu trong `messages.json` (Xanh không nhắc). V1 chọn ngẫu nhiên; sheet V0 dùng câu số 1 (cột "Lời nhắn" của sheet Cảnh báo).
- Chỗ trống điền số thật: `{dsr}` (DSR), `{apr}` (lãi thật cao nhất), `{don_han}` (tỷ lệ dồn hạn), `{so_khoan_nho}` (số khoản nhỏ đang mở), `{so_thang}` (số tháng trả hết thẻ, R09). Phần trăm làm tròn đến số nguyên ("33%"), làm tròn nửa lên. Mỗi quy tắc chỉ dùng chỗ trống của chỉ số nó xét.
- Giọng: Vàng/Cam thân thiện, được dùng emoji; **Đỏ nghiêm túc, không emoji, luôn nối thêm `tro_giup`** (trợ giúp pháp lý miễn phí, công an/113 khi bị đe dọa).
- Không phán xét: câu không chứa từ trong `tu_cam` (so khớp nguyên từ, không phân biệt hoa thường).
- Tần suất nhắc (`tan_suat`, dùng từ V1): Vàng ít, Cam nhiều hơn, Đỏ mỗi ngày và không tắt được.
- Câu R04 nói về luật (Điều 468 BLDS) — **tạm chấp nhận khi chưa có người duyệt pháp lý (D14, 13/12/2026)**; app là bản tham khảo; chỉ phải duyệt trước khi đưa vào kinh doanh (15/12/2026).
- Đổi câu chữ = PATCH; thêm/bỏ chỗ trống = MINOR.

**Chế độ kiểm tra trước khi mua:** người dùng nhập một khoản dự định, hệ thống chạy cả bộ quy tắc như thể khoản đó đã tồn tại, hiển thị mức trước và sau, rồi không lưu gì.

## Yêu cầu phi chức năng, pháp lý và đạo đức

Dữ liệu nợ là thông tin rất nhạy cảm, nên MVP không gửi bất kỳ dữ liệu tài chính nào ra khỏi máy người dùng.

**Phi chức năng**

- Lưu trữ: toàn bộ dữ liệu nằm trên thiết bị (localStorage hoặc file cục bộ); có nút xuất / nhập file JSON và nút xóa toàn bộ dữ liệu.
- Không đăng nhập, không máy chủ lưu dữ liệu, không công cụ theo dõi gắn với cá nhân.
- Thiết kế cho điện thoại trước; nhập một khoản mới trong dưới 30 giây.
- Số hiển thị kiểu Việt Nam ("1,2 triệu"); mọi tính toán dùng đơn vị đồng, làm tròn khi hiển thị.
- Mọi ngưỡng cấu hình được, không viết cứng trong code.

**Pháp lý**

- Chỉ tính toán và cảnh báo; không giới thiệu, so sánh để khuyên chọn, hay nhận hoa hồng từ bất kỳ khoản vay nào.
- Không thương lượng, không liên hệ bên cho vay thay người dùng.
- Tuân thủ Luật Bảo vệ dữ liệu cá nhân 2025 (Luật 91/2025/QH15) và Nghị định 356/2025: có chính sách quyền riêng tư nêu rõ dữ liệu không rời thiết bị.
- Tuyên bố miễn trừ: công cụ tính toán và giáo dục, không phải tư vấn tài chính hay pháp lý.
- Nội dung cảnh báo R04 cần người có chuyên môn luật rà lại trước khi phát hành.

**Đạo đức và giọng văn**

- Không phán xét: mô tả con số và hành động, không dùng từ như "tiêu hoang", "vô trách nhiệm".
- Không khuyến khích vay thêm để trả nợ dưới mọi hình thức.
- Mọi cảnh báo Đỏ (D09) kèm đường dẫn đến kênh trợ giúp thật: công an khi bị đe dọa hoặc đòi nợ kiểu khủng bố, trợ giúp pháp lý miễn phí của nhà nước.

## Tiêu chí nghiệm thu và ca kiểm thử

Bản MVP được nghiệm thu khi toàn bộ ca dưới đây chạy đúng, tự động bằng bộ test. Mọi ca dùng thu nhập 15 triệu/tháng, ngày lương 10, ngưỡng mặc định, trừ khi ghi khác.

| Ca | Đầu vào | Kết quả mong đợi |
| --- | --- | --- |
| T01 | 3 khoản trả 1 + 1,5 + 2,5 triệu/tháng | M = 5 triệu, DSR = 33,3%, R01 Vàng |
| T02 | T01 + khoản 3 triệu/tháng | M = 8 triệu, DSR = 53,3%, R01 Đỏ, mức tổng Đỏ |
| T03 | Nhận 1,2 triệu, 6 kỳ × 230 nghìn | APR ≈ 62,8% (sai số ≤ 0,1 điểm %), R03 Đỏ, tổng chi phí 180 nghìn |
| T04 | Nhận 3 triệu, 6 kỳ × 550 nghìn | APR ≈ 39,2%, R03 Cam (từ 3.0.0, D08; bản 2.x là Vàng) |
| T05 | Vay người quen (ca\_nhan) 2 triệu, 3 kỳ × 700 nghìn | APR ≈ 34,2%, R03 Vàng, R04 Vàng |
| T06 | Mua trước trả sau 1,2 triệu, 6 kỳ × 200 nghìn | APR = 0%, không bật R03 (bộ giải phải xử lý đúng trường hợp lãi bằng 0) |
| T07 | 5 khoản, mỗi khoản 400 nghìn/kỳ | R02 Vàng; R01 không bật (DSR 13,3%) |
| T08 | Các khoản đến hạn ngày 3–5, tổng 2,4 triệu | Dồn hạn 16%, R05 Vàng |
| T09 | Khoản mới muc\_dich = tra\_khoan\_khac | R07 Đỏ, hiển thị kênh trợ giúp |
| T10 | Kiểm tra trước khi mua khoản 2 triệu/tháng trên dữ liệu T01 | Hiển thị DSR 33,3% → 46,7%, số bản ghi không đổi sau khi đóng |
| T11 | tien\_moi\_ky × so\_ky < so\_tien\_nhan, hoặc thu nhập = 0 | Từ chối nhập, báo lỗi rõ ràng, không tính toán (trường hợp bằng nhau là hợp lệ, APR = 0) |
| T12 | Khoản 1 kỳ (so\_ky = 1) | APR tính được, không lỗi chia cho 0 |
| T13 | Trả góp 0% giá 1,8 triệu, 6 kỳ × 300 nghìn, phí chuyển đổi 5% trả lúc đầu (D10) | Nhập thực nhận 1,71 triệu → APR ≈ 19,4%, chi phí 90 nghìn; nhập giá gốc 1,8 triệu → APR 0 (vì vậy phải nhập số đã trừ phí) |
| T14 | Thẻ dư nợ 20 triệu, lãi sao kê 500 nghìn, trả 1 triệu/tháng (D12) | Lãi thật ≈ 34,5%/năm (R03 Vàng), trả hết sau 29 tháng → R09 Vàng; DSR 6,7%. Với the\_so\_thang\_vang = 36 → R09 Xanh |
| T15 | Như T14 nhưng chỉ trả 500 nghìn/tháng | Không bao giờ hết nợ → R09 Đỏ, kèm dòng trợ giúp |
| T16 | Thẻ dư nợ 20 triệu, lãi 0, trả 5 triệu/tháng | Lãi thật 0, 4 tháng → R09 Xanh, R03 Xanh; DSR 33,3% → R01 Vàng |
| T17 | Thẻ có tiền lãi ≥ dư nợ, hoặc trả 0 | Chặn nhập như T11 |
| T18 | Vay cá nhân, nhận 5 triệu, 12 kỳ, mỗi kỳ trả 800 nghìn tiền lãi, gốc trả cuối kỳ (D15) | APR ≈ 493,6% (cùng số liệu nhập kiểu Trả đều chỉ ra ≈ 281,6%), chi phí 9,6 triệu, R03 Đỏ, R04 Đỏ; DSR 5,3% |
| T19 | Như T18, đã trả 11 kỳ | Tiền kỳ tới = 5,8 triệu (lãi + gốc), DSR 38,7% → R01 Vàng; còn phải trả 5,8 triệu |
| T20 | TCTD, nhận 5 triệu, 2 kỳ × 100 nghìn tiền lãi, gốc cuối kỳ | Không bị chặn dù 2 × 100 nghìn < 5 triệu; APR ≈ 26,8%, R03 Vàng |
| T21 | kieu\_tra ngoài danh mục | Chặn nhập như T11 |
| T22 | Thử sốc 20% trên dữ liệu T01 (D16) | Thu nhập 12 triệu, DSR 41,7% → R01 Cam, mức tổng Cam; trụ được ∞ (dư 7 triệu/tháng); mức chung đã lưu vẫn Vàng |
| T23 | Thử sốc 40% trên T01 | Thu nhập 9 triệu, DSR 55,6% → R01 Đỏ |
| T24 | Sốc 100% trên T01, chi thiết yếu 4 triệu, dự phòng 20 triệu | Không tính mức; dư tháng đầu −9 triệu; trụ được 2 tháng (quỹ 11 → 2 → −7 triệu) |
| T25 | Sốc 40% trên T01, chi thiết yếu 6 triệu, dự phòng 15 triệu | Âm 2 triệu/tháng trong 6 tháng (quỹ còn 3 triệu), hết nợ thì dư 3 triệu → trụ được ∞ |
| T26 | Sốc 100% trên T01, chi thiết yếu 4 triệu, dự phòng 60 triệu | Sau 6 tháng còn 6 triệu, rồi âm 4 triệu/tháng → trụ được 7 tháng (nhánh sau tháng H) |
| T27 | Sốc 70% trên T19 (gốc cuối, còn 1 kỳ 5,8 triệu), dự phòng 0 | Thu nhập 4,5 triệu, dư tháng đầu −1,3 triệu → trụ được 0 tháng; DSR 128,9% Đỏ |
| T28 | Sốc 100% trên T15 (thẻ không bao giờ trả hết, 500 nghìn/tháng), dự phòng 2 triệu | Trụ được 4 tháng (quỹ về đúng 0 ở tháng 4 vẫn tính là trụ được) |
| T29 | muc\_soc = 0 hoặc 120%, hoặc tien\_du\_phong âm | Chặn như T11 |

Giá trị APR được tính độc lập bằng oracle Python (`oracle.py`, 64 test) và đối chiếu với hàm RATE của sheet (`verify_sheet.py`: 264/264 ca khớp, 13/12/2026, quy tắc 5.1.0). Thử sốc (T22–T29) chỉ có trên web, không đối chiếu sheet.

## Đặc tả V1 (web chạy trên máy, D13)

V1.0 là trang web tĩnh chạy cùng bộ quy tắc 4.0.0 (từ 13/12/2026: 5.0.0, D15; 5.1.0, D16), tính năng ngang sheet V0 cộng lời nhắn ngẫu nhiên, kiểm tra trước khi mua, xuất/nhập và xóa dữ liệu. Engine viết lại độc lập và phải khớp đáp án oracle 100%.

**Kiến trúc**

| Phần | File | Ghi chú |
| --- | --- | --- |
| Giao diện | `web/index.html`, `web/app.js`, `web/style.css` | HTML + JS thuần (ES module), không thư viện, không build |
| Engine | `web/engine.js` | Hàm thuần, không đụng DOM, không đọc localStorage; chạy được trên Node |
| Cấu hình | `rules.json`, `messages.json` ở gốc repo | App tải bằng đường dẫn tương đối; không chép thành bản thứ hai |
| Đáp án | `golden.json` do `gen_golden.py` sinh từ `oracle.py` + `loi_nhan.py` | 265 ca + 1499 ca thử sốc (T22–T29 và mọi ca hợp lệ × 3 mức gợi ý, có/không chi thiết yếu và dự phòng): bộ `cases.doi_chieu()` dùng chung với `verify_sheet.py` (ca chuẩn, ca biên, 200 người trong `data.xlsx`) + T10 sau khi thêm khoản; `--check` kiểm W02 |
| Test engine | `web/test_engine.mjs` | `node web/test_engine.mjs`, thoát mã 1 nếu lệch |
| Lưu trữ | `web/store.js`, `web/test_store.mjs` | Hàm thuần `xuat`/`nhap` (W05, W06); `node web/test_store.mjs` |

Chạy tại máy: `python -m http.server --bind 127.0.0.1` ở gốc repo (chỉ máy này truy cập được; gốc repo trên máy có dữ liệu khảo sát), mở `http://localhost:8000/web/`. Mở trực tiếp file (`file://`) không tải được cấu hình; khi đó app báo lỗi rõ ràng, không chạy với ngưỡng mặc định ngầm.

**Engine** (tên hàm theo danh mục biến; đầu vào/đầu ra bằng đối tượng JSON). `engine.js` xuất `taoEngine(rules, messages)` trả về 6 hàm dưới; khoản và thẻ là đối tượng có tên trường theo danh mục biến.

- `validate(hoSo, khoan, the, nguong)` → danh sách lỗi `{loai: "nguong" | "du_lieu", thong_bao}`, ngưỡng kiểm trước; có lỗi thì không tính (T11, T17, ngưỡng ngoài khoảng / sai thứ tự / sửa ngưỡng khóa).
- `aprKhoan(so_tien_nhan, so_ky, tien_moi_ky, kieu_tra)` → APR năm; `kieu_tra` bỏ trống = Trả đều; tổng trả = số nhận → 0; giải r bằng chia đôi hoặc Newton có chặn, sai số r ≤ 1e-10; Trả lãi, gốc cuối kỳ theo công thức 8.
- `theChiSo(du_no, tien_lai, tra)` → {apr, so_thang}; so\_thang = ∞ khi trả ≤ tiền lãi (công thức 7).
- `danhGia(hoSo, khoan, the, nguong)` → `{so_khoan_mo, M, dsr, apr_max, don_han, so_khoan_nho, so_thang, muc, muc_tong, muc_goi_y, muc_tong_goi_y, tu_dat}` (cùng khóa với `ket_qua` trong `golden.json`); mức tính cho **cả hai bộ ngưỡng**, chỉ số theo ngưỡng người dùng. `so_thang` = ∞ (`Infinity`; `null` trong JSON) khi có thẻ không trả hết (công thức 7).
- `thuSoc(hoSo, khoan, the, nguong, muc_soc)` → `{thu_nhap_soc, ket_qua, du_thang_dau, thang_tru_duoc}` theo công thức 9 (D16, từ 5.1.0). `ket_qua` có cùng khóa với `danhGia`, hoặc `null` khi muc\_soc = 1. `thang_tru_duoc` = `Infinity` (`null` trong JSON) khi trụ được mãi. Dữ liệu sai hoặc muc\_soc ngoài khoảng → `{loi: [thong_bao, …]}`. `validate` kiểm cả tien\_du\_phong.
- `loiNhan(ketQua, chon)` → câu nhắn theo quy tắc × mức; `chon` là hàm chọn chỉ số câu (app: ngẫu nhiên; test: cố định 0, 1, 2). Đỏ luôn nối `tro_giup`.
- So sánh ngưỡng, làm tròn phần trăm (nửa lên) và so chuỗi danh mục (phân biệt hoa thường, như sau L18) **giống oracle**.

**Màn hình** (điện thoại trước, một trang, thanh tab dưới)

1. **Tổng quan:** mức tổng (màu + chữ, không chỉ màu), M, DSR, lãi thật cao nhất, dồn hạn; bảng R01–R09: mức theo ngưỡng của bạn, mức theo gợi ý, lời nhắn. Nhãn "Đang dùng ngưỡng tự đặt" khi khác gợi ý. Mức Đỏ hiện khối trợ giúp (công an/113, trợ giúp pháp lý miễn phí).
2. **Khoản nợ:** danh sách + thêm/sửa/xóa; nút "Đã trả thêm 1 kỳ" (`ky_da_tra` + 1, không vượt `so_ky`); bật/tắt "Đang trễ hạn". Ô nhập số tiền kèm gợi ý D10 (số thực nhận đã trừ phí).
3. **Thẻ tín dụng:** như sheet "Thẻ tín dụng"; hiện lãi thật/năm và số tháng trả hết ("Không trả hết" khi ∞).
4. **Hồ sơ và ngưỡng:** thu nhập, ngày lương, chi thiết yếu; mỗi ngưỡng có ô nhập giới hạn theo `khoang`, hiện giá trị gợi ý và nguồn căn cứ; ngưỡng khóa hiện nhưng không sửa được; nút "Về gợi ý".
5. **Kiểm tra trước khi mua (T10):** nhập một khoản dự định → hiện mức và DSR trước/sau; đóng lại không lưu gì. Cùng màn có khối **Thử sốc thu nhập** (D16): nút mức gợi ý 20/40/100% kèm nguồn, ô tự nhập mức sốc; hiện thu nhập sau sốc, mức và DSR trước/sau, dư tháng đầu, số tháng trụ được. Nhắc khi chi thiết yếu hoặc tiền dự phòng còn trống. Không lưu muc\_soc.
6. **Dữ liệu:** xuất JSON, nhập JSON, "Xóa hết dữ liệu" (hỏi xác nhận, ghi rõ không hoàn tác được); phiên bản app, phiên bản quy tắc; tuyên bố quyền riêng tư và miễn trừ.

**Lưu trữ và file xuất**

- localStorage, một khóa `ews_v1`. Nội dung = file xuất: `{"phien_ban_du_lieu": 1, "phien_ban_quy_tac": "5.1.0", "ho_so": {...}, "nguong": {...}, "khoan": [...], "the": [...]}`; tên trường theo danh mục biến.
- Nhập file: kiểm bằng `validate`; sai thì từ chối cả file, giữ dữ liệu cũ. `phien_ban_du_lieu` lạ → từ chối; cũ hơn → chuyển đổi một chiều có test (quy tắc mở rộng 3).
- Không cookie, không analytics, không font/CDN bên ngoài; thêm thẻ Content-Security-Policy chặn kết nối ra ngoài.

**Phi chức năng riêng V1:** số hiển thị kiểu Việt Nam ("1,2 triệu", "33,3%"); nhập một khoản dưới 30 giây; mỗi ô có nhãn (đọc được bằng trình đọc màn hình); tải xong trong 1 giây trên máy thường (không thư viện).

**Nghiệm thu V1.0**

| Mã | Kiểm tra | Đạt khi |
| --- | --- | --- |
| W01 | `node web/test_engine.mjs` với `golden.json` | Mức (2 bộ ngưỡng), lời nhắn khớp 100%; APR, DSR, dồn hạn lệch ≤ 1e-6 |
| W02 | `golden.json` sinh lại từ oracle hiện hành | `gen_golden.py` chạy lại không đổi file (đáp án không trôi) |
| W03 | T10 trên app | DSR 33,3% → 46,7%; số khoản không đổi sau khi đóng |
| W04 | T11, T17, ngưỡng ngoài khoảng, sửa ngưỡng khóa | Bị chặn, báo lỗi rõ, không hiện mức |
| W05 | Xuất → xóa hết → nhập lại | Dữ liệu và kết quả giống hệt trước khi xóa |
| W06 | Nhập file sai / phiên bản lạ | Từ chối, dữ liệu cũ còn nguyên |
| W07 | Thử tay trên trình duyệt, khổ 375 px và máy tính | T01, T10, T11, T14 đúng; không có yêu cầu mạng ra ngoài (tab Network) |
| W08 | Thử sốc (D16): `thu_soc` trong `golden.json` + thử tay T22, T24 | Khớp oracle; mức chung đã lưu không đổi sau khi thử |

**Ngoài V1.0 → V1.1:** `ngay_bat_dau`, lịch đến hạn 30 ngày, `ky_da_tra` tự tính, R01 tháng tới, tháng hết nợ. Nhắc hạn và `tan_suat` dùng ở V2. Đưa lên GitHub Pages: P17 (chờ chốt).

## Lộ trình, KPI và kiểm soát code

Mỗi phiên bản chỉ bắt đầu khi phiên bản trước qua được điều kiện chuyển tiếp.

**Từ 16/12/2026 (D17): tạm ngừng phát triển.** Dừng ở V1 với bộ quy tắc 5.1.0; chỉ củng cố (báo cáo kiểm định, CI, căn cứ và độ nhạy ngưỡng, giao diện). V2, V2.5, V3 tạm hoãn.

1. **V0, Google Sheets (1–2 tuần):** bảng nhập khoản, công thức chỉ số, định dạng có điều kiện Xanh / Vàng / Cam / Đỏ. Chuyển tiếp khi T01–T09 đúng và 5–10 người dùng thử đủ 4 tuần.
2. **V1, web chạy trên thiết bị (3–4 tuần):** đủ chức năng MVP, dữ liệu lưu cục bộ, toàn bộ T01–T17 qua bộ test tự động; dữ liệu giả lập (`gen.py`) làm bộ kiểm thử hồi quy.
3. **V2, nhắc hạn + engine cân bằng nợ tất định:** thông báo trên thiết bị trước ngày đến hạn; mô phỏng dòng tiền theo tháng, lộ trình trả nợ theo hai chiến lược (lãi cao trước, khoản nhỏ trước), "dồn thêm X vào khoản Y thì sao". Có oracle và test.
4. **V2.5, lớp giải thích bằng AI (D02):** mô hình ngôn ngữ chỉ giải thích kết quả engine V2 và hỏi gợi nhắc khoản bị quên; không tự tính, không bao giờ gợi ý vay thêm. Chỉ bắt đầu khi engine V2 ổn định, khảo sát cho thấy người dùng cần giải thích, và có cách giữ riêng tư (chỉ gửi số ẩn danh có đồng ý, hoặc mô hình chạy trên máy). Bộ kiểm định viết trước prompt: mọi con số khớp engine, không gợi ý vay thêm, Đỏ kèm kênh trợ giúp, giọng không phán xét.
5. **V3, phân tích hành vi:** từ dữ liệu thử nghiệm đã ẩn danh và được đồng ý, đo cảnh báo nào làm người dùng thay đổi hành vi, hiệu chỉnh ngưỡng.

**KPI**

| Chỉ số | Cách đo | Mục tiêu thử nghiệm |
| --- | --- | --- |
| Tỷ lệ còn dùng sau 4 tuần | Số người còn nhập khoản tuần thứ 4 / số người bắt đầu | Chưa xác định, đặt sau V0 |
| Cảnh báo được làm theo | Người dùng bấm "đã làm" hoặc tự khai khi phỏng vấn | Chưa xác định |
| DSR trung bình | So sánh tháng đầu với tháng thứ hai | Giảm |
| Kiểm tra trước khi mua dẫn đến bỏ mua | Số lần kiểm tra không dẫn đến khoản mới trong 7 ngày | Theo dõi |

**Quản trị mô hình (D04)**

Bộ quy tắc được quản lý như một mô hình rủi ro ở ngân hàng: một nguồn cấu hình, có phiên bản, mọi thay đổi có hồ sơ.

- **Một nguồn ngưỡng:** mọi ngưỡng và trạng thái áp dụng của R01–R09 nằm trong `rules.json`. Sheet, engine và oracle đều đọc từ đây; không viết cứng ngưỡng trong code.
- **Ba lớp tách nhau:** chỉ số (code, mỗi chỉ số một hàm có test) → quy tắc (cấu hình) → mức tổng (mức nặng nhất). Đổi ngưỡng hoặc bật/tắt quy tắc không phải sửa code; thêm quy tắc cần chỉ số mới thì chỉ thêm một hàm chỉ số.
- **Phiên bản** `MAJOR.MINOR.PATCH`: MAJOR khi đổi logic hoặc thêm/bỏ quy tắc; MINOR khi đổi ngưỡng; PATCH khi đổi câu chữ. Mỗi kết quả cảnh báo ghi kèm phiên bản bộ quy tắc đã dùng.
- **Oracle độc lập:** oracle chỉ được đọc chung `rules.json`, phần tính phải viết riêng, không dùng chung code với engine.
- **Quy trình đổi quy tắc:** ghi quyết định (`DECISIONS.md`) → sửa đặc tả → sửa/thêm ca kiểm thử → sửa `rules.json` và tăng phiên bản → chạy toàn bộ test → đối chiếu sheet. Thiếu bước nào thì không phát hành.
- **Nhật ký lỗi** (`ISSUES.md`): mỗi lỗi có mã, mức độ, cách phát hiện, trạng thái, cách sửa.
- **Bản đã phát hành không tự cập nhật** (bản sao Google Sheets của người dùng): khi đổi phiên bản phải gửi lại bản mới.

**Quy trình kiểm soát code do AI viết**

1. Người làm dự án viết hoặc cập nhật đặc tả này trước; AI chỉ viết code theo đặc tả.
2. Viết bộ test T01–T17 trước hoặc cùng lúc với code; code chỉ được nhận khi qua toàn bộ.
3. Đối chiếu độc lập: oracle Python viết riêng (`oracle.py`), sheet tính lại bằng LibreOffice so với oracle (`verify_sheet.py`), rồi thử tay trên Google Sheets.
4. Ghi **nhật ký lỗi**: lỗi AI gây ra, cách phát hiện, cách sửa. Ghi **nhật ký quyết định**: thay đổi ngưỡng, quy tắc và lý do.
5. Mọi thay đổi quy tắc cảnh báo phải cập nhật lại đặc tả và ca kiểm thử tương ứng.
