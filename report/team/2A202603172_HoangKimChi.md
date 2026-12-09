# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603172
- **Họ và tên:** Hoàng Kim Chi
- **Tên nhóm:** BTSD

## Phần việc và bằng chứng

**Phần em đã thực hiện trước khi tích hợp**

- **Quy tắc hồ sơ.** Code TODO-1 (`todo1_hoso_phieu`) và TODO-2 (`todo2_hoso_chia_tap_ma_tran`) được đưa vào cùng commit engine của Quyen (`605c3c7`). Tôi soát lại hai hàm theo docstring TODO gốc và bảng mã QC: chỉ clip `real` cần phiếu, phiếu phải đúng người, đủ 6 mục, người tham gia tự tick, còn hiệu lực; checker thiếu phiếu cơ bản đã bỏ khỏi `main()`. Trên CAB-L01, phần hồ sơ bắt đủ 11/11 lỗi bắt buộc, không có cờ nhầm, kể cả 21 ảnh synthetic không có phiếu.
- **Duyệt cờ hồ sơ CAB-B01.** Đã đối chiếu cả 29 cờ với bảng gốc, ghi trên nhánh hồ sơ vào `ket-qua/issue_list.csv` (I-001, I-002, I-008 đến I-031, I-056 đến I-058). Kết quả: 29 lỗi thật, 0 cờ nhầm, ứng với 18 lỗi riêng biệt. Với mỗi cờ có tên bảng, khóa dòng và cột làm bằng chứng.
- **Kiểm ngoài cờ.** Rà toàn bộ 354 dòng manifest, 56 phiếu, 110 người và đếm lại 15 ô ma trận: chưa thấy lỗi bổ sung trong phạm vi các trường được rà.
- **Tích hợp.** Sửa công cụ duyệt và bộ test để chạy trên Windows (nhánh `cheese1501/windows-fixes`, 25/25 test đạt), chạy lại report CAB-B01 và xác nhận trùng từng byte với bản đã commit. Viết mục 1 và phần hồ sơ của Ô 4 trong `report/team/group_report.md`.

[Báo cáo gốc](https://github.com/Cheese1501/K5-L23-Day23-BTSD-Cabin-Data-QC/blob/5af12977f2887bd92b6dc13c2afaf86546500917/report/team/2A202603172_HoangKimChi.md) · [Commit sửa Windows](https://github.com/Cheese1501/K5-L23-Day23-BTSD-Cabin-Data-QC/commit/223e4abd904aa2e1aee39e910c09c3904664820a)

**Phân công sau tích hợp.** Lượt đối chiếu hồ sơ trên bổ sung cho kết quả chung. Em được phân công rà soát guideline DMS/OMS, đối chiếu bằng chứng và phối hợp kiểm chéo với Bách. Phần việc gồm kiểm tra consent, độ phủ dữ liệu, synthetic trong test; đối chiếu state, event, EAR và thứ tự điểm landmark; kiểm vị trí ghế, tuổi, thuộc tính belt và mask. Em cần rà lại các minh chứng bằng văn bản, ảnh I-005 và đề xuất hành động theo guideline; hỗ trợ nhóm rà soát hồ sơ nộp.

**Khối lượng được phân công:** 19 cờ QC và 5 mẫu ngoài cờ, tổng cộng **24 mục**. Theo danh sách kết quả có MJ hỗ trợ, 17 cờ được ghi nhận là lỗi thật, 2 cờ nhầm; 3/5 mẫu ngoài cờ có lỗi ghi nhận và 2/5 mẫu không phát hiện lỗi. Đây là kết quả ghi nhận theo phân công, không phải xác nhận rằng em đã kiểm độc lập toàn bộ các mục.

**Cờ QC theo phần:**

| Phần | Số cờ | Mã issue |
|---|---:|---|
| Hồ sơ | 7 | I-017, I-021, I-025, I-029, I-030, I-031, I-056 |
| DMS | 6 | I-003, I-034, I-039, I-042, I-043, I-059 |
| OMS | 6 | I-005, I-006, I-007, I-047, I-063, I-070 |

**Mẫu ngoài cờ (seed 23):**

| Mã mẫu | Phần | Đối tượng | Kết quả ghi nhận |
|---|---|---|---|
| SP-02 | OMS | Ảnh 13 | Không phát hiện lỗi |
| SP-06 | DMS | cab_1006, f128 | Box mặt cắt cằm |
| SP-10 | DMS | cab_1004, f3 | Box mặt cắt cằm |
| SP-14 | DMS | cab_1004, f62 | Box mặt cắt cằm |
| SP-18 | Hồ sơ | cab_2049.mp4 | Không phát hiện lỗi |

**Bằng chứng:** [Danh sách issue](../../ket-qua/issue_list.csv) · [Danh sách mẫu ngoài cờ](../../ket-qua/spot_check.csv) · [Báo cáo nhóm Ô 4](group_report.md).
[Ảnh minh chứng I-005](../../ket-qua/issue/I-005-8ff989320ecc-14919011efea2771.png).

## Điều rút ra

Cờ I-012 (`cab_2094.mp4`, `phieu_sai_nguoi`) nhìn qua giống lỗi gõ nhầm mã phiếu: clip của P002 nhưng ghi phiếu C001 của P001. Khi mở bảng thì thấy P002 có phiếu C002 hiệu lực, nên việc cần làm là sửa `consent_id`, không phải xóa clip. Nhưng không được sửa ngay theo cờ: nếu chính `person_id` mới là chỗ sai (người trong clip thật ra là P001) thì đổi phiếu sẽ hợp thức hóa sai lệch. Vì vậy hành động ghi là xác minh người trong clip trước, tạm giữ clip tới khi sửa. Cũng clip này nằm trong nhóm làm P002 bị rò rỉ train/test (I-028), nên hai issue cần xử lý cùng lúc.

Phần script không thấy được: phiếu có chữ ký thật hay không, và số điện thoại, địa chỉ hay biển số xuất hiện trong video. Hai phần này cần người kiểm khi nhận phiếu gốc và khi xem video.

I-039 ghi nhận EAR trái thấp nhưng mắt vẫn mở qua kính tại frame 154, 162 và 171. Cần đối chiếu hình ảnh trước khi đổi state, không chỉ dựa vào EAR. I-005 và I-063 cùng liên quan đến người #18 ghi S5 nhưng hông ở S4; ảnh minh chứng I-005 giúp kiểm lại vị trí ghế và tránh sửa hai lần. SP-06, SP-10, SP-14 ghi nhận box mặt cắt cằm dù các điểm landmark có thể nằm trong box. Em cần so ảnh gốc với overlay và quy định rectangle track quanh mặt để xác nhận phạm vi cần sửa; SP-02 và SP-18 không ghi nhận lỗi trong phạm vi đã rà. Bài học là guideline và hình ảnh phải được dùng đồng thời để phân biệt lỗi thật với cờ nhầm.

Em cần xác nhận lại các kết luận có AI hỗ trợ theo ảnh gốc hoặc hồ sơ và guideline; không coi quyết định trong CSV là bằng chứng kiểm duyệt độc lập. Các mẫu ngoài cờ hiện chưa có ảnh đính kèm trong CSV.
