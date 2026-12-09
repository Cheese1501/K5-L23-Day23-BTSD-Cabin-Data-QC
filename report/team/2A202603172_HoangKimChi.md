# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603172
- **Họ và tên:** Hoàng Kim Chi
- **Tên nhóm:** BTSD

## Phần việc và bằng chứng

Em được phân công rà soát guideline DMS/OMS, đối chiếu bằng chứng và phối hợp kiểm chéo với Bách. Phần việc gồm kiểm tra consent, độ phủ dữ liệu, synthetic trong test; đối chiếu state, event, EAR và thứ tự điểm landmark; kiểm vị trí ghế, tuổi, thuộc tính belt và mask. Em cần rà lại các minh chứng bằng văn bản, ảnh I-005 và đề xuất hành động theo guideline; hỗ trợ nhóm rà soát hồ sơ nộp.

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

I-039 ghi nhận EAR trái thấp nhưng mắt vẫn mở qua kính tại frame 154, 162 và 171. Cần đối chiếu hình ảnh trước khi đổi state, không chỉ dựa vào EAR. I-005 và I-063 cùng liên quan đến người #18 ghi S5 nhưng hông ở S4; ảnh minh chứng I-005 giúp kiểm lại vị trí ghế và tránh sửa hai lần. SP-06, SP-10, SP-14 ghi nhận box mặt cắt cằm dù các điểm landmark có thể nằm trong box. Em cần so ảnh gốc với overlay và quy định rectangle track quanh mặt để xác nhận phạm vi cần sửa; SP-02 và SP-18 không ghi nhận lỗi trong phạm vi đã rà. Bài học là guideline và hình ảnh phải được dùng đồng thời để phân biệt lỗi thật với cờ nhầm.

Em cần xác nhận lại các kết luận có AI hỗ trợ theo ảnh gốc hoặc hồ sơ và guideline; không coi quyết định trong CSV là bằng chứng kiểm duyệt độc lập. Các mẫu ngoài cờ hiện chưa có ảnh đính kèm trong CSV.
