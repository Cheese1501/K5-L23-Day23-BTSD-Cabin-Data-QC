# Báo cáo cá nhân · Day 23

- MSSV: 2A202603172
- Họ và tên: Hoàng Kim Chi
- Tên nhóm: BTSD

## Phần việc và bằng chứng

Phụ trách phần hồ sơ và tích hợp (xem `TEAM.md`).

- **Quy tắc hồ sơ.** Code TODO-1 (`todo1_hoso_phieu`) và TODO-2 (`todo2_hoso_chia_tap_ma_tran`) được đưa vào cùng commit engine của Quyen (`605c3c7`). Tôi soát lại hai hàm theo docstring TODO gốc và bảng mã QC: chỉ clip `real` cần phiếu, phiếu phải đúng người, đủ 6 mục, người tham gia tự tick, còn hiệu lực; checker thiếu phiếu cơ bản đã bỏ khỏi `main()`. Trên CAB-L01, phần hồ sơ bắt đủ 11/11 lỗi bắt buộc, không có cờ nhầm, kể cả 21 ảnh synthetic không có phiếu.
- **Duyệt cờ hồ sơ CAB-B01.** Đã đối chiếu cả 29 cờ với bảng gốc, ghi vào `ket-qua/issue_list.csv` (I-001, I-002, I-008 đến I-031, I-056 đến I-058). Kết quả: 29 lỗi thật, 0 cờ nhầm, ứng với 18 lỗi riêng biệt. Với mỗi cờ có tên bảng, khóa dòng và cột làm bằng chứng.
- **Kiểm ngoài cờ.** Rà toàn bộ 354 dòng manifest, 56 phiếu, 110 người và đếm lại 15 ô ma trận: không thấy lỗi hồ sơ bị lọt.
- **Tích hợp.** Sửa công cụ duyệt và bộ test để chạy trên Windows (nhánh `cheese1501/windows-fixes`, 25/25 test đạt), chạy lại report CAB-B01 và xác nhận trùng từng byte với bản đã commit. Viết mục 1 và phần hồ sơ của Ô 4 trong `report/team/group_report.md`.

## Điều rút ra

Cờ I-012 (`cab_2094.mp4`, `phieu_sai_nguoi`) nhìn qua giống lỗi gõ nhầm mã phiếu: clip của P002 nhưng ghi phiếu C001 của P001. Khi mở bảng thì thấy P002 có phiếu C002 hiệu lực, nên việc cần làm là sửa `consent_id`, không phải xóa clip. Nhưng không được sửa ngay theo cờ: nếu chính `person_id` mới là chỗ sai (người trong clip thật ra là P001) thì đổi phiếu sẽ hợp thức hóa sai lệch. Vì vậy hành động ghi là xác minh người trong clip trước, tạm giữ clip tới khi sửa. Cũng clip này nằm trong nhóm làm P002 bị rò rỉ train/test (I-028), nên hai issue cần xử lý cùng lúc.

Phần script không thấy được: phiếu có chữ ký thật hay không, và số điện thoại, địa chỉ hay biển số xuất hiện trong video. Hai phần này cần người kiểm khi nhận phiếu gốc và khi xem video.
