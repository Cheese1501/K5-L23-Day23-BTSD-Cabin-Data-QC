# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

**Người lập:** Nhóm BTSD · **Ngày lập:** 09/12/2026 · **Guideline:** Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì

Nhóm em chạy QC trên ba phần của CAB-B01. Engine sinh **75 cờ, trong đó 45 cờ mức cao**. Bảng dưới đếm theo dòng của report. Một đoạn video hoặc một annotation có thể xuất hiện ở nhiều dòng.

[Report CAB-B01](../../ket-qua/report_CAB-B01.csv)

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ | 354 dòng manifest (300 real, 54 synthetic), 354 dòng chia tập, 15 ô ma trận phụ kiện × ánh sáng | 29 | 26 |
| DMS | 8 clip, 2.880 frame, 11 dòng sự kiện, 143.695 dòng landmark mặt | 24 | 2 |
| OMS | 40 ảnh, 264 annotation COCO (97 người, 150 dây an toàn, 10 ghế trẻ em, 7 vật), 1.632 dòng điểm pose | 22 | 17 |
| **Tổng** | | **75** | **45** |

Nhóm em đối chiếu từng hàm đang chạy để tách bảy module bắt buộc, bốn nhóm nâng cao và các phép kiểm có sẵn. Các module dùng chung đầu vào nên chỉ cộng hai cột số cờ.

[Mã QC Engine](../../src/kiem_cabin.py)

| Module | Phạm vi và nội dung kiểm | Số cờ | Mức cao |
|---|---|---:|---:|
| TODO-1 · Phiếu đồng ý | 300 dòng real. Đối chiếu mã phiếu, người tham gia, sáu mục tick, người tick và trạng thái rút đồng ý | 17 | 17 |
| TODO-2 · Chia tập và độ phủ | 354 dòng manifest. Tìm synthetic trong test, một người ở nhiều tập và ô ma trận thiếu clip thật | 7 | 4 |
| TODO-3 · Sự kiện và frame | 8 clip. So hai chiều giữa đoạn nhãn và sự kiện, kiểm giá trị nhãn và sự kiện cùng loại chồng lấn | 7 | 0 |
| TODO-4 · EAR thích nghi | 8 clip. Xét từng mắt trong các frame mở, tìm đoạn từ 5 frame liên tiếp có EAR dưới 45% trung vị mở của chính mắt đó | 3 | 0 |
| TODO-5 · Cấu trúc landmark | 2.880 frame. Tìm ID điểm trùng, thiếu cụm điểm, xung đột Occluded/Outside và đảo trái/phải theo ảnh | 5 | 0 |
| TODO-6 · Mask dây an toàn | 40 ảnh. Kiểm thiếu mask chéo, mask phủ cổ tay Visible và giao nhau trên 30% diện tích mask nhỏ hơn | 4 | 4 |
| TODO-7 · Pose | 97 annotation người. Kiểm thiếu skeleton, trạng thái điểm, phạm vi gán khi thấy ít điểm và thứ tự trái/phải của vai, hông | 5 | 5 |
| Nâng cao · Danh tính | 354 dòng manifest. Tìm dạng tên, tọa độ và biển số trong tên tệp hoặc ghi chú | 3 | 3 |
| Nâng cao · MAR và kịch bản | 8 clip. So độ mở miệng với nhãn và số sự kiện từng loại với kịch bản | 4 | 0 |
| Nâng cao · OMS | 40 ảnh. Đối chiếu ghế theo hông, căn cứ gán belt và quan hệ giữa trẻ với ghế trẻ em | 10 | 5 |
| Nâng cao · Vị trí landmark | 2.880 frame. Kiểm điểm ngoài box, cụm điểm nhảy giữa hai frame và thứ tự mắt–mũi–miệng khi nhìn thẳng | 3 | 0 |
| Kiểm cơ bản có sẵn | Danh tính trong hồ sơ (2 cờ), biên và thời lượng sự kiện DMS (2), trùng ghế, tuổi hoặc thiếu thuộc tính OMS (3) | 7 | 7 |
| **Tổng** | | **75** | **45** |

### Kết quả Baseline và After

Trên **lô luyện CAB-L01 có đáp án**, nhóm em thu được kết quả:

| Chỉ số | Baseline | After |
|---|---:|---:|
| Precision bắt buộc | 26,7% | 96,3% |
| Recall bắt buộc | 30,8% | 100% |
| Số lỗi bắt buộc phát hiện | 8/26 | 26/26 |
| Điểm script bắt buộc | 0/40 | 40/40 |

Grader ghép theo loại lỗi, đối tượng và vị trí rồi loại cờ trùng khi tính điểm. Kết quả này chỉ áp dụng cho lô luyện có đáp án, không đại diện cho độ chính xác hoặc recall của CAB-B01.

[Baseline](../../ket-qua/baseline/metrics.txt) · [After](../../ket-qua/after/metrics.txt)

## 2. Người xem gì

### 2.1. Kiểm duyệt các cờ do máy phát hiện

Bản rà ban đầu có MJ hỗ trợ. Với DMS, đối chiếu frame mẫu, nhãn và biên sự kiện; với OMS, so ảnh gốc với box, mask, pose và vùng ghế; với hồ sơ, tra bảng theo khóa dòng và cột liên quan.

Nhóm phân công theo mã cờ: Chi 19, Bách 19, Quyền 19 và Mạnh 18, tổng cộng 75 cờ. Giữ phân công ban đầu cho 17 cờ OMS mức cao: Chi 5, Bách 4, Quyền 4 và Mạnh 4.

Các cờ cùng ảnh hoặc cùng đối tượng trong một phần do cùng người xử lý. Đây là phân công xử lý, không phải xác nhận từng thành viên đã kiểm độc lập.

[Danh sách issue](../../ket-qua/issue_list.csv)

| Phần | Cờ đã có quyết định / cờ máy | Cờ xác nhận lỗi thật | Cờ nhầm | Precision ước lượng theo cờ |
|---|---:|---:|---:|---:|
| Hồ sơ | 29/29 | 29 | 0 | 100,0% |
| DMS | 24/24 | 21 | 3 | 87,5% |
| OMS | 22/22 | 17 | 5 | 77,3% |
| **Toàn lô** | **75/75** | **67** | **8** | **89,3%** |

Nhóm em ghép mã issue với dòng report rồi kiểm lại phần, đối tượng, vị trí và mã quy tắc.

**17/17 cờ OMS mức cao đã có quyết định**, gồm 16 cờ lỗi thật và 1 cờ nhầm (I-050). Danh sách đã đáp ứng về số lượng đối với mốc tối thiểu 20 cờ và bao phủ toàn bộ OMS mức cao; các thành viên cần xác nhận lại bằng chứng thực tế để hoàn tất yêu cầu kiểm duyệt của con người.

Tỷ lệ 67/75 tính theo **cờ đã duyệt**, không phải số lỗi độc lập. Chẳng hạn, I-036, I-040 và I-041 cùng dẫn tới việc sửa nhãn mắt trên một đoạn.

I-005 có ảnh PNG đính kèm. Trên ảnh 0003, cả #15 và #18 đều ghi S5, nhưng #15 nằm ở S5 còn hông #18 nằm trong khung S4. I-063 xác nhận vị trí hông của #18, vì vậy một lần sửa thuộc tính ghế xử lý được cả hai cờ.

74 dòng còn lại ghi bằng chứng bằng văn bản như khóa hồ sơ, frame, annotation hoặc tọa độ.

[Ảnh minh chứng I-005](../../ket-qua/issue/I-005-8ff989320ecc-14919011efea2771.png)

**Đối chiếu hồ sơ độc lập của Chi.** Trong bản rà trước tích hợp, Chi kiểm 354 dòng manifest (6 ghi chú có nội dung), 56 phiếu, 110 người và đếm lại 15 ô ma trận. Chi ghi nhận 29/29 cờ hồ sơ đúng và chưa thấy lỗi bổ sung trong phạm vi các bảng đã rà. Theo cách gộp theo phiếu của Chi, 29 cờ tương ứng 18 vấn đề riêng biệt. C021 ảnh hưởng 5 clip, C026 ảnh hưởng 5 clip và C045 ảnh hưởng 4 clip. Cờ hồ sơ vẫn chỉ chiếm 29 trong tổng 75. Lượt rà toàn bảng này cũng tách riêng với 5 hồ sơ trong 20 mẫu seed 23. [Bản Ô 4 của Chi trên nhánh hồ sơ](https://github.com/Cheese1501/K5-L23-Day23-BTSD-Cabin-Data-QC/blob/5af12977f2887bd92b6dc13c2afaf86546500917/report/team/group_report.md)

Nhóm em ghép hai bảng theo phần, đối tượng, vị trí và quy tắc. Cả 29 dòng khớp mã issue và quyết định. Cột bằng chứng khác câu chữ ở cả 29 dòng. Các điểm cần giữ hoặc xác nhận khi xử lý được liệt kê dưới đây.

| Issue trong hai bảng | Khác biệt và việc cần xác nhận |
|---|---|
| I-001, I-002, I-056–I-058 | Chi ghi khóa nguồn hoặc chuỗi định danh cụ thể. Bản nhóm lược chi tiết nhạy cảm. Tra bảng gốc khi sửa, tránh lặp lại dữ liệu định danh trong hồ sơ nộp. |
| I-008, I-022 | Chi bổ sung ghi chú phiếu gửi sau hoặc đồng ý miệng. Hai dòng cùng thiếu mã phiếu cho dữ liệu real. |
| I-009/010/014/016/023, I-011/013/018/020, I-015/017/019/021/024 | Chi bổ sung người, số clip dùng chung và ngày rút của C021. Xác nhận phạm vi xử lý cả nhóm clip. Chi đề xuất xóa dữ liệu đã rút; bản nhóm yêu cầu cách ly trước và xác minh quy trình xử lý. |
| I-012 | Chi xác định C002 là phiếu hiệu lực của P002. Cần xác minh người trong clip trước khi đổi liên kết từ C001. |
| I-025–I-028 | Ba mẫu synthetic đều nằm ở test. Chi đề xuất đưa về train; nhóm cần chốt tập đích. Với P002, Chi liệt kê 1 clip train và 5 clip test; bản nhóm dẫn một clip mỗi tập. Chốt tập đích cho toàn bộ P002. |
| I-029–I-031 | Hai bảng ghi cùng số clip 7, 0, 8 trên mục tiêu 10. Chi dẫn mục tiêu và phép đếm, nhóm dẫn khóa nối bảng. Cần tính lại sau khi cách ly dữ liệu. |

### 2.2. Kiểm tra mẫu ngoài cờ — False Negative Audit

Để đánh giá khả năng bỏ lọt lỗi của QC Engine, nhóm em bổ sung chức năng **Kiểm tra ngoài cờ** vào Human Verification Tool.

Bộ chọn sử dụng seed cố định **23**, lấy 20 mẫu ngoài phạm vi cờ đã biết, gồm 5 ảnh OMS, 10 frame DMS và 5 bản ghi hồ sơ.

Với DMS, bộ chọn loại các clip có cờ cấp clip, các đoạn frame đã bị gắn cờ và vùng đệm 3 frame quanh mỗi đoạn. Việc lấy mẫu được thực hiện riêng theo từng phần và không làm thay đổi dữ liệu gốc hoặc report 75 cờ.

MJ đã hỗ trợ rà và ghi bằng chứng cho 20/20 mẫu. Kết quả ghi nhận như sau:

| Phần | Số mẫu đã rà | Mẫu có lỗi bỏ lọt | Không phát hiện lỗi | Tỷ lệ mẫu có lỗi |
|---|---:|---:|---:|---:|
| OMS | 5 | 2 | 3 | 40% |
| DMS | 10 | 10 | 0 | 100% |
| Hồ sơ | 5 | 0 | 5 | 0% |
| **Tổng** | **20** | **12** | **8** | **60%** |

**Các dạng lỗi bỏ lọt:**

| Dạng lỗi | Số mẫu | Mã mẫu | Hướng xử lý |
|---|---:|---|---|
| Bounding box người cắt phần cẳng chân nhìn thấy | 2 | SP-01, SP-04 | Nới box đến hết phần người nhìn thấy, không vẽ thêm phần bị che |
| Bounding box mặt cắt phần cằm nhìn thấy | 10 | SP-06 đến SP-15 | Điều chỉnh mép dưới box mặt và rà lại các keyframe lân cận |

Hai mẫu OMS cho thấy các annotation người tại ghế S4 chưa bao phủ toàn bộ phần cẳng chân nhìn thấy. Trong DMS, lỗi box mặt cắt cằm xuất hiện lặp lại trên 5 clip khác nhau.

Kết quả này cho thấy QC Engine có thể phát hiện lỗi cấu trúc và tính nhất quán nhưng chưa kiểm tra đầy đủ phạm vi bao phủ bounding box dựa trên ảnh gốc.

Tỷ lệ 60% chỉ phản ánh 12/20 mẫu được rà, không đại diện cho tỷ lệ lỗi hay recall của toàn bộ CAB-B01. Các frame thuộc cùng một clip có thể chứa lỗi tương quan và không được coi là các lỗi độc lập.

Kết quả hiện được lưu với bằng chứng dạng văn bản và chưa có ảnh minh chứng đính kèm trong danh sách spot check. Phân công 5 mẫu/người được giữ nguyên để các thành viên xác nhận lại.

[Danh sách và bằng chứng ngoài cờ](../../ket-qua/spot_check.csv)

### 2.3. Phân bổ tổng khối lượng kiểm duyệt

| Thành viên | Cờ QC được phân công | Mẫu ngoài cờ | Mẫu ngoài cờ có lỗi ghi nhận | Tổng mục phụ trách |
|---|---:|---:|---:|---:|
| Hoàng Quang Quyền | 19 | 5 | 3 | 24 |
| Hoàng Kim Chi | 19 | 5 | 3 | 24 |
| Phạm Gia Bách | 19 | 5 | 3 | 24 |
| Hồ Đăng Mạnh | 18 | 5 | 3 | 23 |
| **Tổng** | **75** | **20** | **12** | **95** |

Tổng cộng 95 mục đã có kết quả ghi nhận, bao gồm 75 cờ của QC Engine và 20 mẫu ngoài cờ. Hai tập kết quả được thống kê riêng để tránh làm sai lệch precision của Engine.

### 2.4. Công cụ hỗ trợ kiểm duyệt

Nhóm em xây dựng Human Verification Tool để hỗ trợ:

- Hiển thị ảnh gốc và annotation overlay.
- Kiểm tra bounding box, segmentation mask, pose và facial landmark.
- Đối chiếu trạng thái frame và sự kiện DMS.
- Kiểm tra hồ sơ theo khóa dữ liệu.
- Ghi quyết định, bằng chứng và hướng xử lý.
- Phân công công việc theo thành viên.
- Kiểm tra mẫu ngoài cờ.
- Lưu tiến độ và xuất kết quả QC.

Theo kết quả kiểm thử công cụ, 27/27 test đạt, bao gồm kiểm thử lấy mẫu, phân công, xuất CSV, xuất ảnh và kiểm thử hồi quy luồng duyệt cờ.

[Mã Human Verification Tool](../../src/kiem_duyet.py)

## 3. Rủi ro đã biết (nói thật phần còn lọt)

### 3.1. False Positive — Cờ nhầm

| Quy tắc | Cờ nhầm / tổng cờ của quy tắc | Kết quả đối chiếu và cách xử lý |
|---|---:|---|
| Ghế trẻ em thiếu box trẻ | 4/5 | I-064, I-067, I-070 và I-072 là ghế trống hợp lệ. Riêng I-069 thấy đầu và thân trẻ nhưng thiếu box người. Nhóm em giữ bước mở ảnh cho cả hai tình huống. |
| Đếm sự kiện theo kịch bản | 2/3 | I-060 đếm cả sự kiện quá ngắn; I-061 đếm hai dòng sự kiện chồng nhau. Cần rà thời lượng và gộp sự kiện đúng biên trước khi kết luận sai số lần thực hiện. |
| EAR lệch nhãn mắt | 1/3 | I-039 có EAR trái thấp nhưng qua kính vẫn thấy mắt mở ở các frame 154, 162 và 171. Ngưỡng theo clip còn phụ thuộc điểm mí và chất lượng các frame gán open. Với I-040/I-041, hình ảnh lại xác nhận mắt khép. |
| Thiếu mask dây chéo | 1/2 | I-050 xuất phát từ nhãn fastened ở người bị che thân. I-068 xác nhận thiếu căn cứ gán belt. Cần xem vùng dây nhìn thấy được trước khi yêu cầu vẽ mask. |

### 3.2. False Negative — Lỗi bỏ lọt

Qua việc rà 20 mẫu ngoài cờ, nhóm em ghi nhận 12 mẫu có lỗi mà Engine không phát hiện.

**Đối với DMS:** 10/10 frame được rà có bounding box mặt cắt phần cằm nhìn thấy. Các điểm landmark mắt, mũi và miệng vẫn có thể nằm trong box, khiến quy tắc kiểm tra hình học không sinh cờ.

**Đối với OMS:** 2/5 ảnh được rà có bounding box người không bao phủ hết phần cẳng chân nhìn thấy. Các thuộc tính ghế, pose và quan hệ giữa annotation vẫn có thể hợp lệ dù phạm vi box chưa đầy đủ.

Hai dạng lỗi này cho thấy hạn chế của phương pháp rule-based QC khi chỉ kiểm tra dữ liệu annotation mà không trực tiếp đánh giá độ khớp với nội dung ảnh.

Nhóm em đề xuất bổ sung quy tắc hoặc mô hình hỗ trợ đánh giá phạm vi bounding box so với vật thể nhìn thấy, kết hợp xác nhận của người kiểm duyệt.

### 3.3. Các rủi ro khác

Landmark có thể đặt sai nhưng vẫn nằm trong box, giữ đúng thứ tự và dịch chuyển đều nên vượt qua kiểm hình học.

Với pose, engine kiểm trái/phải của vai và hông; khi các mốc bị che, căn cứ xác định ghế yếu đi. Cổ tay khoanh chéo vẫn có thể hợp lệ.

Với segmentation, điểm cổ tay chỉ đại diện cho một vị trí trên bàn tay; mask có thể lấn sang ngón tay hoặc lệch khỏi dây mà vẫn không chạm điểm đó.

Các quy tắc dựa vào nhãn sẵn có. Một người bị thiếu hẳn box, một box quá rộng hoặc một nhãn hành vi sai nhưng nhất quán giữa các bảng đều có thể lọt.

### 3.4. Giới hạn của kết quả đánh giá

- Precision 89,3% trên CAB-B01 được ước lượng từ 67/75 cờ có kết luận.
- Tỷ lệ 60% mẫu có lỗi ngoài cờ được tính trên 20 mẫu bổ sung.
- Hai chỉ số trên có đơn vị đánh giá và tập mẫu khác nhau, không được cộng gộp để tính recall.
- Các lỗi lặp lại trên cùng clip hoặc annotation không nhất thiết là các lỗi độc lập.
- Kết quả kiểm tra ngoài cờ có AI hỗ trợ và cần được người kiểm xác nhận lại theo ảnh gốc và guideline.
- CAB-B01 chưa có đáp án chuẩn để chấm recall toàn lô.
- Recall 100% chỉ áp dụng cho 26 lỗi bắt buộc có đáp án trên CAB-L01.

## 4. Quyết định lô: Release / Hold / Rework

**Nhóm em đề xuất REWORK.**

Lô cần sửa cả hồ sơ sử dụng dữ liệu, cách chia tập và annotation DMS, OMS trước khi bàn giao.

Riêng I-009 ghi nhận clip liên kết với phiếu đã rút đồng ý, I-012 ghi nhận phiếu sai người và I-028 xác nhận một người xuất hiện ở cả train và test. Ba vấn đề này đủ để dừng bàn giao phiên bản hiện tại.

Ngoài ra, việc rà mẫu ngoài cờ ghi nhận hai dạng lỗi bounding box chưa được QC Engine phát hiện. Đây là căn cứ bổ sung để đề xuất rà soát chất lượng annotation trên phạm vi rộng hơn.

[Danh sách issue và hành động đề xuất](../../ket-qua/issue_list.csv) · [Kết quả kiểm tra ngoài cờ](../../ket-qua/spot_check.csv)

| Thứ tự | Việc cần hoàn tất trước bàn giao | Căn cứ và điều kiện kiểm lại |
|---|---|---|
| 1 | Cách ly các bản ghi có vấn đề đồng ý. Đối chiếu phiếu gốc, người ký và hiệu lực. Ẩn tên, tọa độ và biển số; đồng bộ khóa nếu đổi tên tệp. | I-008–I-024 về consent; I-001, I-002, I-056–I-058 về định danh. Danh sách bàn giao chỉ giữ bản ghi real có căn cứ sử dụng hợp lệ. |
| 2 | Đưa ba mẫu synthetic ra khỏi test, gom dữ liệu cùng người về một tập và tính lại ma trận sau khi cách ly dữ liệu. | I-025–I-028. Ba ô khẩu trang hiện có 7/10 clip ở đêm IR, 0/10 ở nắng gắt và 8/10 ở hầm. Bổ sung clip thật hợp lệ để đạt mục tiêu hoặc thống nhất lại phạm vi bàn giao (I-029–I-031). |
| 3 | Sửa nhãn DMS và OMS theo ảnh/frame đã xác nhận. Gom các cờ chung nguyên nhân thành một lần sửa. | Căn lại sự kiện ngáp I-032/I-033 và nhãn mắt I-036/I-040/I-041. Sửa ghế #18 theo I-005/I-063, mask phủ tay theo I-049, pose thiếu theo I-055 và box trẻ thiếu theo I-069. |
| 4 | Xác nhận và xử lý lỗi bỏ lọt từ quá trình kiểm tra ngoài cờ. | Rà box người OMS theo SP-01 và SP-04; rà box mặt DMS theo SP-06–SP-15. Kiểm tra thêm các annotation tương tự, không chỉ sửa các mẫu được chọn. |
| 5 | Chạy lại Engine trên bản đã sửa, đối chiếu từng issue với thay đổi hoặc lý do giữ nhãn. | Lưu report mới, kiểm lại toàn bộ OMS mức cao, xác nhận việc xử lý các lỗi đã ghi nhận. |
| 6 | Thực hiện kiểm tra ngoài cờ sau Rework. | Kiểm tra lại 20 mẫu cũ và lấy thêm mẫu mới độc lập. Lưu bằng chứng, thống kê lỗi còn tồn tại và đánh giá lại điều kiện bàn giao. |

### Tổng kết kết quả QC

| Chỉ số | Kết quả |
|---|---:|
| Precision trên lô luyện CAB-L01 | 96,3% |
| Recall trên lô luyện CAB-L01 | 100% |
| Điểm script bắt buộc trên lô luyện | 40/40 |
| Số test công cụ đạt theo báo cáo kiểm thử | 27/27 |
| Tổng cờ CAB-B01 | 75 |
| Cờ đã có quyết định | 75/75 |
| OMS mức cao đã có quyết định | 17/17 |
| Cờ xác nhận lỗi thật | 67 |
| Cờ nhầm | 8 |
| Precision ước lượng theo cờ CAB-B01 | 89,3% |
| Mẫu ngoài cờ đã rà | 20/20 |
| Mẫu ngoài cờ có lỗi ghi nhận | 12/20 |
| Mẫu ngoài cờ không phát hiện lỗi | 8/20 |
| Tỷ lệ mẫu ngoài cờ có lỗi | 60% |
| Tổng số mục có kết quả ghi nhận | 95/95 |
| Recall trên CAB-B01 | Chưa xác định |
| **Quyết định lô** | **REWORK** |

Qua bài thực hành, nhóm em nhận thấy QC tự động giúp giảm khối lượng rà soát, chuẩn hóa quy trình kiểm tra và phát hiện những lỗi có thể mô tả bằng quy tắc.

Tuy nhiên, kết quả kiểm tra ngoài cờ cho thấy một hệ thống có precision và recall cao trên lô luyện vẫn có thể bỏ lọt các dạng lỗi chưa được định nghĩa trong bộ quy tắc.

Vì vậy, nhóm em đề xuất kết hợp QC Engine, Human Verification và kiểm tra mẫu ngoài cờ thành một quy trình kiểm soát chất lượng thống nhất. Chỉ xem xét Release sau khi các vấn đề về consent, data leakage và chất lượng annotation đã được xử lý, kiểm tra lại và xác nhận bằng bằng chứng phù hợp.