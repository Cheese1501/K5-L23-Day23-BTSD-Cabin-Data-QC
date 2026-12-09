# Kết quả kiểm thử Day 23

CAB-L01 đạt 40/40 điểm script bắt buộc. CAB-B01 sinh 75 cờ cần xem lại, gồm 29 cờ hồ sơ, 24 DMS và 22 OMS. Hai lần chạy độc lập trên CAB-B01 cho CSV giống nhau từng byte. Repository chỉ có đáp án CAB-L01. Điểm cộng tối đa +10 do Coach đánh giá riêng cho bốn nhóm.

## Before / After trên CAB-L01

| Phạm vi | Trúng trước → sau | Cờ nhầm trước → sau | Bỏ lọt trước → sau | Precision trước → sau | Recall trước → sau |
|---|---:|---:|---:|---:|---:|
| Bắt buộc | 8 → 26 | 22 → 1 | 18 → 0 | 26,7% → 96,3% | 30,8% → 100% |
| Nâng cao | 0 → 5 | 0 → 5 | 5 → 0 | 0% → 50% | 0% → 100% |

Tổng số cờ tăng từ 30 lên 50. Trong kết quả sau, grader ghép 31 lỗi riêng biệt, loại 13 cờ trùng khỏi phép tính precision và tính 6 cờ nhầm. Các file dùng chung phiếu, hai mắt hoặc nhiều quy tắc cùng chỉ tới một sự kiện có thể sinh nhiều bằng chứng cho cùng một lỗi. Điểm script tăng từ 0/40 lên 40/40. Chi tiết từng loại nằm trong [baseline](baseline/metrics.txt) và [kết quả sau](after/metrics.txt).

## Các mốc chạy grader

| Nhóm vừa chạy | Tổng cờ | Trúng riêng biệt | Trùng | Nhầm |
|---|---:|---:|---:|---:|
| Baseline | 30 | 8 | 0 | 22 |
| Phiếu đồng ý | 19 | 10 | 8 | 1 |
| Chia tập và ma trận | 23 | 14 | 8 | 1 |
| Đối chiếu sự kiện và frame | 28 | 17 | 9 | 2 |
| EAR | 30 | 17 | 11 | 2 |
| Nhận giá trị nguồn `synth` của manifest | 32 | 19 | 11 | 2 |
| Cấu trúc landmark | 36 | 22 | 12 | 2 |
| Mask | 40 | 24 | 12 | 4 |
| Pose | 43 | 26 | 13 | 4 |
| Danh tính | 42 | 26 | 13 | 3 |
| MAR và kịch bản | 44 | 26 | 13 | 5 |
| OMS nâng cao | 50 | 29 | 13 | 8 |
| Vị trí landmark | 53 | 30 | 13 | 10 |
| Sau rà soát cờ nhầm và bỏ lọt | 50 | 31 | 13 | 6 |

## Phân tích sai số

- **Baseline.** Checker cũ hỏi phiếu cho 21 mẫu synthetic và bắt chữ GPS ngay cả khi ghi chú chỉ nói GPS tắt. Những cờ này đã được loại.
- **Một cờ nhầm bắt buộc.** Ảnh 13, ann=73 có nhãn fastened, cả hai vai khuất và thiếu mask chéo. Grader ghép cờ thiếu căn cứ xác định belt. Phép kiểm mask cũng nêu thiếu mask theo nhãn hiện tại. Người kiểm cần xác minh belt trước khi quyết định có cần vẽ mask.
- **Năm cờ nhầm nâng cao.** Hai clip có số dòng sự kiện khác kịch bản nhưng đáp án chỉ ghi lỗi ở mức sự kiện. Ảnh 2 có cờ hông ở S4 trong khi nhãn là S3, đáp án ghi lỗi trùng ghế. Ảnh 1 và 16 có ghế trẻ em thiếu box trẻ trong vùng ghế. Đáp án nhận diện ảnh 16 là ghế trống hợp lệ. Metadata chưa đủ để phân biệt ghế trống với trẻ bị thiếu box, nên ứng viên này có mức thấp.
- **Bỏ lọt.** Grader cuối cùng ghép đủ 31/31 lỗi. Khi thử lần đầu, bộ kiểm vị trí bỏ sót điểm mũi có tọa độ ngoài box vì điểm mang nhãn Occluded. Phép kiểm ngoài box hiện xét cả điểm Occluded có tọa độ. EAR và MAR dùng điểm Visible.
- **Định vị.** Mã quy tắc và schema của hai CSV cuối đã được đối chiếu với bảng mã và trình đọc của grader. DMS dùng số frame thực, khoảng tính cả hai đầu. Cờ kịch bản dùng vị trí rỗng. OMS dùng ID annotation kèm image_id. Grader cho dung sai 3 frame và ghép một-một.

## Bằng chứng thử tự động và giới hạn

20/20 unit test đạt, gồm 8 test có sẵn và 12 test mới. Các ca mới tạo bảng và polygon trong bộ nhớ, độc lập với hai lô và đáp án. Chi tiết nằm trong [test quy tắc](../tests/test_rules.py).

| Nhóm nâng cao | Ca tạo cờ trong unit test | Đối chứng | Giới hạn |
|---|---|---|---|
| Danh tính | Họ tên có dấu, cặp tọa độ không có tiền tố GPS, biển số | GPS tắt, tọa độ ngoài miền | Regex phụ thuộc cách viết tên và biển số. Một cặp số hợp miền vẫn có thể mang nghĩa khác. |
| MAR và kịch bản | Miệng nhãn talk có MAR cao 10 frame, thiếu sự kiện dự kiến | MAR thấp khi nói, chuỗi cao chỉ 9 frame, số sự kiện đúng | Chọn MAR ≥0,60 cho khoảng mở rõ trên schema môi trong của lô. Nói và ngáp có thể cùng mở miệng lớn. Kịch bản so số dòng đã gán theo loại. |
| OMS | Hông khác seat, trẻ ở ghế có nhãn khác, vai khuất và thiếu dây chéo | Trẻ ở đúng ghế, vai khuất nhưng có mask chéo | Dùng trung điểm hai hông Visible, ghép người với ghế trẻ em bằng tâm box. Ảnh có nhiều người hoặc bị che cần kiểm tay. |
| Vị trí mặt | Điểm Occluded ngoài box, mắt nhảy và nằm dưới mũi ở tư thế front | Mặt ổn định, frame cách quãng, đầu ngửa | Jitter dùng các điểm chung của từng skeleton, chuẩn hóa theo box. Thứ tự dọc chỉ được kiểm khi head=front. |

EAR cần đủ điểm để tính từng mắt và cần frame gán open làm mốc. Nếu phần lớn nhãn open của clip đã sai thì median có thể bị lệch. Phép kiểm mask đọc polygon COCO và so giao theo diện tích mask nhỏ hơn. Quy tắc phủ tay sử dụng vị trí cổ tay Visible làm đại diện cho bàn tay. Các tệp kết quả là bằng chứng chạy máy. Quyết định sửa nhãn và quyết định lô cần kiểm tay.

## Tái tạo

Chạy từ thư mục gốc sau khi cài requirements.

```sh
python -m unittest discover -s tests -v
python src/kiem_cabin.py luyen/CAB-L01 --out /tmp/report_CAB-L01.csv
python src/cham_report.py /tmp/report_CAB-L01.csv luyen/dap_an_CAB-L01.csv --submitted ket-qua/after/report_CAB-L01.csv
python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```
