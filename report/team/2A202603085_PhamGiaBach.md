# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603085
- **Họ và tên:** Phạm Gia Bách
- **Tên nhóm:** BTSD

## Phần việc và bằng chứng

Em được phân công tổng hợp thống kê và rà soát báo cáo Ô 4, phối hợp kiểm chéo với Chi. Phần việc gồm kiểm tra định danh, consent và chia tập; đối chiếu thời lượng, biên sự kiện, MAR, tọa độ landmark; phân tích mask trùng, mask phủ tay, belt thiếu căn cứ và ghế trẻ em. Em cần đối chiếu số liệu giữa report, issue list, spot check và báo cáo nhóm; kiểm tra các cờ cùng nguyên nhân và căn cứ quyết định Rework.

Bằng chứng phân công của em là cột người xử lý trong bảng issue và người kiểm trong bảng SP bên dưới. Nhánh hồ sơ ban đầu có kế hoạch giao Bài 3/pose cho em. Lịch sử các nhánh được đối chiếu chưa có commit của em triển khai TODO-5/7.

**Khối lượng được phân công:** 19 cờ QC và 5 mẫu ngoài cờ, tổng cộng **24 mục**. Theo danh sách kết quả có MJ hỗ trợ, 16 cờ được ghi nhận là lỗi thật, 3 cờ nhầm; 3/5 mẫu ngoài cờ có lỗi ghi nhận và 2/5 mẫu không phát hiện lỗi. Đây là kết quả ghi nhận theo phân công, không phải xác nhận rằng em đã kiểm độc lập toàn bộ các mục.

**Cờ QC theo phần:**

| Phần | Số cờ | Mã issue |
|---|---:|---|
| Hồ sơ | 8 | I-001, I-009, I-012, I-015, I-019, I-023, I-027, I-058 |
| DMS | 6 | I-037, I-038, I-061, I-062, I-074, I-075 |
| OMS | 5 | I-048, I-049, I-050, I-067, I-068 |

**Mẫu ngoài cờ (seed 23):**

| Mã mẫu | Phần | Đối tượng | Kết quả ghi nhận |
|---|---|---|---|
| SP-03 | OMS | Ảnh 1 | Không phát hiện lỗi |
| SP-07 | DMS | cab_1008, f94 | Box mặt cắt cằm |
| SP-11 | DMS | cab_1004, f181 | Box mặt cắt cằm |
| SP-15 | DMS | cab_1008, f333 | Box mặt cắt cằm |
| SP-19 | Hồ sơ | cab_2043.mp4 | Không phát hiện lỗi |

**Bằng chứng:** [Danh sách issue](../../ket-qua/issue_list.csv) · [Danh sách mẫu ngoài cờ](../../ket-qua/spot_check.csv) · [Báo cáo nhóm Ô 4](group_report.md).

## Điều rút ra

I-050 ghi nhận thiếu mask dây chéo nhưng thân người bị che; I-068 chỉ ra thuộc tính belt=fastened thiếu căn cứ. Hướng xử lý là xác minh lại belt và không vẽ mask xuyên vật che. SP-07, SP-11 và SP-15 ghi nhận box mặt cắt cằm; em cần đối chiếu ảnh và guideline để xác nhận trước khi đề xuất sửa. SP-03 và SP-19 không ghi nhận lỗi trong phạm vi đã rà. Kết quả chung 67/75 cờ đúng tương ứng precision ước lượng 89,3%; 12/20 mẫu ngoài cờ có lỗi ghi nhận, tương ứng 60% trên mẫu. Hai chỉ số có đơn vị khác nhau và không được dùng để tính recall toàn CAB-B01. Các lỗi lặp trong cùng clip cũng không phải các lỗi độc lập.

Em cần xác nhận lại các kết luận có AI hỗ trợ theo ảnh gốc hoặc hồ sơ và guideline; không coi quyết định trong CSV là bằng chứng kiểm duyệt độc lập. Các mẫu ngoài cờ hiện chưa có ảnh đính kèm trong CSV.
