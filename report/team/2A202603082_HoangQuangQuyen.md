# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603082
- **Họ và tên:** Hoàng Quang Quyền
- **Tên nhóm:** BTSD

## Phần việc và bằng chứng

Em phụ trách xây dựng và tích hợp QC Engine, chạy baseline và đánh giá trên CAB-L01. Kết quả của nhóm đối với các lỗi bắt buộc: precision 26,7% → 96,3%, recall 30,8% → 100% và điểm script 0/40 → 40/40. Em phát triển công cụ Human Verification để hiển thị ảnh/frame, overlay, annotation và hồ sơ; hỗ trợ lưu quyết định, xuất CSV và bổ sung tab kiểm tra ngoài cờ. Công cụ có kết quả kiểm thử 27/27 theo báo cáo kiểm thử của nhóm. Em phối hợp phân công, tổng hợp issue và báo cáo Ô 4.

Các commit 605c3c7 và 1c7553a ghi nhận phần engine, công cụ và test trên nhánh của em. Commit 29f0e62 bổ sung luồng ngoài cờ và hồ sơ nộp. Phần sửa xuất CSV trên Windows và lượt rà riêng 29 cờ hồ sơ do Chi đóng góp.

**Khối lượng được phân công:** 19 cờ QC và 5 mẫu ngoài cờ, tổng cộng **24 mục**. Theo danh sách kết quả có MJ hỗ trợ, 17 cờ được ghi nhận là lỗi thật, 2 cờ nhầm; 3/5 mẫu ngoài cờ có lỗi ghi nhận và 2/5 mẫu không phát hiện lỗi. Đây là kết quả ghi nhận theo phân công, không phải xác nhận rằng em đã kiểm độc lập toàn bộ các mục.

**Cờ QC theo phần:**

| Phần | Số cờ | Mã issue |
|---|---:|---|
| Hồ sơ | 7 | I-002, I-010, I-013, I-016, I-020, I-024, I-028 |
| DMS | 6 | I-035, I-036, I-040, I-041, I-045, I-046 |
| OMS | 6 | I-051, I-052, I-053, I-054, I-064, I-072 |

**Mẫu ngoài cờ (seed 23):**

| Mã mẫu | Phần | Đối tượng | Kết quả ghi nhận |
|---|---|---|---|
| SP-01 | OMS | Ảnh 25, người #174 | Box cắt cẳng chân nhìn thấy |
| SP-05 | OMS | Ảnh 32 | Không phát hiện lỗi |
| SP-09 | DMS | cab_1002, f80 | Box mặt cắt cằm |
| SP-13 | DMS | cab_1001, f28 | Box mặt cắt cằm |
| SP-17 | Hồ sơ | cab_2018.mp4 | Không phát hiện lỗi |

**Bằng chứng:** [Danh sách issue](../../ket-qua/issue_list.csv) · [Danh sách mẫu ngoài cờ](../../ket-qua/spot_check.csv) · [Báo cáo nhóm Ô 4](group_report.md).
[QC Engine](../../src/kiem_cabin.py) · [Human Verification Tool](../../src/kiem_duyet.py) · [Baseline](../../ket-qua/baseline/metrics.txt) · [After](../../ket-qua/after/metrics.txt).

## Điều rút ra

Qua I-036, I-040 và I-041, cùng đoạn frame 92–109 của cab_1004 có ba cờ dẫn đến một việc sửa nhãn mắt. Khi tổng hợp, cần gom theo nguyên nhân để không đếm hoặc sửa trùng. I-064 và I-072 lại là ghế trẻ em trống hợp lệ, không cần thêm box người. Trong mẫu ngoài cờ, SP-01 ghi nhận box người S4 #174 cắt cẳng chân và SP-09, SP-13 ghi nhận box mặt cắt cằm. Em cần đối chiếu ảnh gốc, overlay và guideline trước khi xác nhận, rồi đề xuất nới box đến hết phần nhìn thấy và rà các keyframe liên quan. Các quy tắc hiện tại chưa kiểm được độ bao phủ thực tế của box; em đề xuất bổ sung kiểm tra theo ảnh, không suy ra recall toàn lô từ 20 mẫu.

Em cần xác nhận lại các kết luận có AI hỗ trợ theo ảnh gốc hoặc hồ sơ và guideline; không coi quyết định trong CSV là bằng chứng kiểm duyệt độc lập. Các mẫu ngoài cờ hiện chưa có ảnh đính kèm trong CSV.
