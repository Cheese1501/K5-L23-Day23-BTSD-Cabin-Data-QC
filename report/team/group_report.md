# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Hoàng Kim Chi (tổng hợp); quyen (DMS), manh (OMS), bach (Bài 3)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì

Report sinh bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`: 75 cờ. Trên lô luyện CAB-L01, cùng script đạt recall bắt buộc 100% (26/26), precision bắt buộc 96,3%.

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 110 người, 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame, 11 sự kiện, 143.695 điểm mặt | 24 | 2 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 150 seatbelt, 10 child_seat, 7 item), 96 skeleton pose | 22 | 17 |

## 2. Người xem gì

- Đã mở ảnh/video hoặc bảng: … cờ (cách chọn: tất cả 17 cờ OMS mức cao + toàn bộ 29 cờ hồ sơ + mẫu DMS và Bài 3; tổng ít nhất 20 cờ).
- Trong số đã mở: … lỗi thật, … hợp lệ  ->  precision ước lượng = … %.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): … mục, thấy … lỗi -> ước lượng lỗi lọt ≈ …

**Hồ sơ (Cheese1501).** Đã đối chiếu cả 29 cờ với `manifest.csv`, `phieu_dong_y.csv`, `nguoi_tham_gia.csv`, `chia_tap.csv` và `muc_tieu.json`: 29 lỗi thật, 0 cờ nhầm. 29 cờ ứng với 18 lỗi riêng biệt vì một phiếu sai kéo theo mọi clip dùng phiếu đó (C021: 5 clip, C026: 5 clip, C045: 4 clip). Ngoài cờ, đã rà toàn bộ 354 dòng manifest, 6 ghi chú không rỗng, 56 phiếu và đếm lại 15 ô ma trận: không thấy lỗi lọt. Ghi chú `cab_2019.mp4` "GPS tắt khi thu" không có tọa độ nên hợp lệ, script không cờ là đúng.

**DMS (quyen), Bài 3 (bach), OMS (manh).** …

## 3. Rủi ro đã biết (nói thật phần còn lọt)

- Loại lỗi script không thấy được:
  - Hồ sơ: script chỉ đọc giá trị trong bảng. Nó không biết phiếu có chữ ký thật hay không, và nếu `person_id` trong manifest đã sai thì phép đối chiếu phiếu cũng sai theo. Danh tính chỉ bắt tên dạng `Ho_Ten` hoặc họ phổ biến, tọa độ và biển số; số điện thoại, địa chỉ, biển số hay khuôn mặt người ngoài xuất hiện trong video không được kiểm.
  - Ma trận đếm số clip, không đếm số người: một ô đủ 10 clip vẫn có thể chỉ đến từ một hai người.
  - DMS/OMS: …
- Quy tắc còn báo nhầm nhiều:
  - Hồ sơ: không có cờ nhầm trên CAB-B01. Cờ phiếu bị lặp theo từng clip, nên số cờ (29) lớn hơn số lỗi (18).
  - DMS/OMS: …

## 4. Quyết định lô: Release / Hold / Rework

- Quyết định: …… (chốt sau khi có kết quả DMS/OMS). Riêng phần hồ sơ đã đủ để **không Release**.
- Lý do (dẫn mã issue):
  - Phiếu C021 của P021 đã rút ngày 2026-12-01 nhưng 5 clip vẫn trong lô: I-009, I-010, I-014, I-016, I-023.
  - 11 clip có phiếu chưa hợp lệ hoặc thiếu phiếu: C026 thiếu mục rút lại (I-015, I-017, I-019, I-021, I-024), C045 do nhân viên tick (I-011, I-013, I-018, I-020), thiếu phiếu (I-008, I-022). Clip cab_2094 của P002 dùng phiếu C001 của P001 (I-012).
  - Lộ danh tính trong tên file và ghi chú: I-001, I-002, I-056, I-057, I-058.
  - Chia tập sai: 3 ảnh synthetic trong test (I-025, I-026, I-027), P002 có clip ở cả train và test (I-028).
  - Thiếu phủ ma trận ở hàng khẩu trang: I-029, I-030, I-031.
  - DMS/OMS: …
- Việc phải xong trước khi gửi khách:
  - Xóa 5 clip và nhãn của P021, ghi log, báo team model.
  - Tạm giữ clip của P026, P045, P035, P039 tới khi có phiếu hợp lệ; sửa `consent_id` của cab_2094 thành C002 sau khi xác minh người.
  - Đổi tên 2 file chứa họ tên; xóa tọa độ và biển số khỏi `ghi_chu`.
  - Chuyển syn_0001–0003 về train; đưa cab_2074.mp4 của P002 về test.
  - Thu thêm clip thật: khau_trang × nang_gat 10, × dem_ir 3, × ham 2.
  - DMS/OMS: …
