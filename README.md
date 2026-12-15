# Dự án cá nhân 1: Cảnh báo sớm nợ cá nhân

Hệ thống cảnh báo sớm (Early Warning System) cho nợ tiêu dùng của người trẻ 18–30 tuổi. Người dùng chỉ nhập các khoản rủi ro: mua trước trả sau, thẻ tín dụng, app vay, trả góp, vay người quen. Hệ thống tính tỷ lệ trả nợ trên thu nhập (DSR), lãi suất thật/năm và cảnh báo theo 4 mức Xanh / Vàng / Cam / Đỏ.

Dự án làm theo quy trình **model validation** ở ngân hàng: tự viết đặc tả, tự làm chuẩn đối chiếu (oracle) độc lập, và kiểm soát code do AI viết bằng test, nhật ký lỗi và nhật ký quyết định.

**Dùng thử ngay:** https://nguyenduchuyhoanghoithue-cmyk.github.io/du-an-ca-nhan-1-canh-bao-som-no-ca-nhan/web/ — mở trên trình duyệt, không cần cài. Dữ liệu chỉ lưu trong trình duyệt của bạn, không gửi đi đâu. Bản tham khảo, không phải tư vấn tài chính hay pháp lý.

**Trạng thái (16/12/2026):** bộ quy tắc 5.1.0; V0 trên Google Sheets (template 4.0.0, đóng băng — D18), 2 đợt khảo sát (20 hồ sơ); V1 web đạt nghiệm thu W01–W08, có thử sốc thu nhập. **Tạm ngừng phát triển tính năng, đang củng cố (D17).**

**Báo cáo kiểm định mô hình:** [`VALIDATION.md`](VALIDATION.md) — giả định, phương pháp, kết quả, hạn chế.

## Bằng chứng kiểm soát

| Kiểm tra | Kết quả |
| --- | --- |
| Oracle Python với ca chuẩn T01–T29 + ca biên | 64/64 test (`test_oracle.py`) |
| Câu nhắn theo mức (đủ ô, chỗ trống, từ cấm) | 14/14 test (`test_loi_nhan.py`) |
| Sheet (LibreOffice tính lại) so với oracle: ca chuẩn, ca biên, 200 người giả lập | 264/264 ca khớp (`verify_sheet.py`) |
| Engine web V1 viết độc lập chỉ từ đặc tả (phiên AI riêng, không xem code oracle) so với đáp án oracle | 265/265 ca + 1499/1499 ca thử sốc khớp (`node web/test_engine.mjs`); lưu/xuất/nhập 7/7 (`node web/test_store.mjs`); quá trình này lộ ra 4 lỗi L25–L28 ở đặc tả, bộ ca và test |
| Thử trên Google Sheets thật sau mỗi lần tải template | Ghi trong `JOURNAL.md` |
| Lỗi do AI gây ra và cách phát hiện | 35 lỗi (L01–L35), `ISSUES.md` |
| Quyết định thiết kế và lý do | D01–D17, `DECISIONS.md` |

## Đọc theo thứ tự

0. [`VALIDATION.md`](VALIDATION.md) — báo cáo kiểm định, đọc đầu tiên.
1. [`SPEC.md`](SPEC.md) — đặc tả: mô hình dữ liệu, công thức, 9 quy tắc, căn cứ ngưỡng, ca kiểm thử, lộ trình.
2. [`DECISIONS.md`](DECISIONS.md) — nhật ký quyết định (ví dụ D02: vì sao LLM chỉ được giải thích, không được tính).
3. [`ISSUES.md`](ISSUES.md) — nhật ký lỗi.
4. [`JOURNAL.md`](JOURNAL.md) — nhật ký dự án và thí nghiệm E01…
5. [`SURVEY_V0.md`](SURVEY_V0.md), [`SURVEY_V2.md`](SURVEY_V2.md) — kết quả khảo sát, đã ẩn danh.

## File

| File | Vai trò |
| --- | --- |
| `rules.json` | Nguồn duy nhất của ngưỡng, danh mục, nhóm; có phiên bản `MAJOR.MINOR.PATCH` |
| `messages.json` | Câu nhắn theo quy tắc × mức |
| `oracle.py`, `loi_nhan.py` | Oracle độc lập: kiểm tra đầu vào, APR (IRR), thẻ tín dụng, mức cảnh báo, câu nhắn |
| `cases.py` | Đầu vào ca chuẩn, dùng chung cho test và template |
| `build.py` | Sinh template Google Sheets `ews.xlsx` |
| `gen.py` | Sinh dữ liệu **giả lập** `data.xlsx` kèm đáp án oracle |
| `verify_sheet.py` | Đối chiếu tự động sheet với oracle |

## Chạy

```
python test_oracle.py
python test_loi_nhan.py
python build.py ews.xlsx
python gen.py data.xlsx 200 42
python verify_sheet.py   # cần LibreOffice
```

App web V1 (dữ liệu chỉ lưu trong trình duyệt):

```
node web/test_engine.mjs
node web/test_store.mjs
python -m http.server 8000 --bind 127.0.0.1   # rồi mở http://localhost:8000/web/
```

Trên Windows, đặt `PYTHONIOENCODING=utf-8` trước khi chạy `gen.py`.

## Dữ liệu và đạo đức

- `data.xlsx` là dữ liệu **giả lập**. Không thu thập dữ liệu nợ/lương của cá nhân cụ thể từ mạng.
- Dữ liệu khảo sát gốc không có trong repo. Kết quả khảo sát chỉ ghi dạng ẩn danh (S01–S20).
- Sản phẩm không giới thiệu khoản vay, không nhận hoa hồng. Mọi cảnh báo Đỏ kèm hướng dẫn liên hệ công an / trợ giúp pháp lý miễn phí.
- Đây là công cụ tính toán và giáo dục, không phải tư vấn tài chính hay pháp lý.

Tác giả: Nguyễn Đức Huy Hoàng — sinh viên Fintech, PTIT.
