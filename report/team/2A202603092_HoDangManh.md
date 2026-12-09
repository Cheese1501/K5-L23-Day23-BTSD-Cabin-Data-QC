# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603092
- **Họ và tên:** Hồ Đăng Mạnh
- **Tên nhóm:** BTSD

## Phần việc và bằng chứng

Em được phân công kiểm thử công cụ, rà soát hồ sơ nộp và phối hợp kiểm chéo với Quyền. Phần việc gồm đối chiếu phiếu đồng ý, định danh và chia tập; kiểm tra thời lượng và biên sự kiện, ID landmark trùng, điểm nhảy; rà pose thiếu, vị trí ghế và box trẻ. Em cần kiểm tra khả năng mở ảnh/frame, lưu quyết định, xuất CSV, minh chứng và rà soát prompt AI cùng các thành phần hồ sơ trước khi nộp.

Bảng issue và bảng SP bên dưới ghi nhận các mục em phụ trách. Kế hoạch cũ giao phần mask cho em. Lịch sử các nhánh được đối chiếu chưa có commit của em triển khai TODO-6. Chi ghi kết quả thử trên Windows ở commit 223e4ab.

**Khối lượng được phân công:** 18 cờ QC và 5 mẫu ngoài cờ, tổng cộng **23 mục**. Theo danh sách kết quả có MJ hỗ trợ, 17 cờ được ghi nhận là lỗi thật, 1 cờ nhầm; 3/5 mẫu ngoài cờ có lỗi ghi nhận và 2/5 mẫu không phát hiện lỗi. Đây là kết quả ghi nhận theo phân công, không phải xác nhận rằng em đã kiểm độc lập toàn bộ các mục.

**Cờ QC theo phần:**

| Phần | Số cờ | Mã issue |
|---|---:|---|
| Hồ sơ | 7 | I-008, I-011, I-014, I-018, I-022, I-026, I-057 |
| DMS | 6 | I-004, I-032, I-033, I-044, I-060, I-073 |
| OMS | 5 | I-055, I-065, I-066, I-069, I-071 |

**Mẫu ngoài cờ (seed 23):**

| Mã mẫu | Phần | Đối tượng | Kết quả ghi nhận |
|---|---|---|---|
| SP-04 | OMS | Ảnh 5, người #31 | Box cắt cẳng chân nhìn thấy |
| SP-08 | DMS | cab_1006, f85 | Box mặt cắt cằm |
| SP-12 | DMS | cab_1006, f279 | Box mặt cắt cằm |
| SP-16 | Hồ sơ | cab_2196.mp4 | Không phát hiện lỗi |
| SP-20 | Hồ sơ | syn_0009.png | Không phát hiện lỗi |

**Bằng chứng:** [Danh sách issue](../../ket-qua/issue_list.csv) · [Danh sách mẫu ngoài cờ](../../ket-qua/spot_check.csv) · [Báo cáo nhóm Ô 4](group_report.md).
[Prompt AI](../../ket-qua/prompt_ai.md).

## Điều rút ra

I-004 ghi nhận sự kiện eyes_closed chỉ 6 frame, dưới ngưỡng 16 frame; I-060 lại đếm sự kiện đó như một lần nhắm kéo dài ngoài kịch bản. Cần xử lý sự kiện không đạt thời lượng trước khi đếm số lần hành vi. I-069 ghi nhận thiếu box trẻ trên ghế, khác với ghế trống hợp lệ. Ngoài cờ, SP-04 ghi nhận box người S4 #31 cắt cẳng chân, SP-08 và SP-12 ghi nhận box mặt cắt cằm. Em cần đối chiếu ảnh gốc và overlay, xác nhận phần nhìn thấy, đề xuất nới box đúng phạm vi và kiểm lại keyframe lân cận. SP-16 và SP-20 không ghi nhận lỗi hồ sơ trong phạm vi đã rà. Bài học là kiểm thử phần mềm đạt không đồng nghĩa dữ liệu đã sạch; cần kiểm thêm mẫu ngoài cờ và lưu bằng chứng.

Em cần xác nhận lại các kết luận có AI hỗ trợ theo ảnh gốc hoặc hồ sơ và guideline; không coi quyết định trong CSV là bằng chứng kiểm duyệt độc lập. Các mẫu ngoài cờ hiện chưa có ảnh đính kèm trong CSV.
