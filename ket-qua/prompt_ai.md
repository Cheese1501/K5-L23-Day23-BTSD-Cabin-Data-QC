# Nhờ trợ lý AI viết một quy tắc kiểm — Adaptive EAR (TODO-4)

Yêu cầu thực tế trong cuộc trao đổi triển khai Day 23 là: “Adaptive EAR: tính EAR riêng từng mắt, sử dụng median EAR của frame mở mắt trong từng clip, ngưỡng 45%, phát hiện đoạn bất thường liên tiếp từ 5 frame.” Bốn mục dưới đây trình bày lại yêu cầu đó theo mẫu nộp, bổ sung tên cột và quy ước từ mã nguồn của bài.

## Prompt theo mẫu 4 phần

1. **Dữ liệu đầu vào.** Dùng `dms/frames.csv` với các cột `clip, frame, eye` và `dms/face_points.csv` với `clip, frame, group, skeleton, point_id, x, y, occluded, outside`. Nối hai bảng bằng `(clip, frame)`. Trong mỗi frame, `group` xác định nhóm điểm của một khuôn mặt. Tọa độ tính bằng pixel, trái/phải tính theo ảnh. Video 30 fps, vị trí báo cáo tính bằng số frame, gồm cả hai đầu.
2. **Quy tắc theo guideline.** Với mỗi mắt, lấy tổng hai khoảng cách dọc chia cho hai lần khoảng cách giữa hai khóe. Mắt trái dùng khóe 14–18 và hai cặp dọc 15–21, 17–19. Mắt phải dùng khóe 22–26 và hai cặp dọc 23–29, 25–27. Trong từng clip, với từng nhóm mặt và từng mắt, tính trung vị EAR trên các frame có nhãn `eye=open` và đủ sáu điểm Visible. Gắn một cờ cho mỗi đoạn **ít nhất 5 frame liên tiếp** có `eye=open` và **EAR < 0,45 × trung vị**. EAR bằng ngưỡng không thỏa điều kiện. [Quy ước điểm và công thức EAR](../src/cabin_chuan.py) · [Hướng dẫn Day 23](../README.md)
3. **Kết quả đầu ra.** Thêm cờ vào danh sách dùng để xuất `ket-qua/report_CAB-B01.csv`. Giữ đúng bảy cột: `phan=dms`, `doi_tuong=<clip>`, `vi_tri=<start>-<end>`, `quy_tac=ear_vs_nhan`, `muc=tb`, `bai=Bài 3`. Cột thứ bảy, `chi_tiet`, ghi nhóm mặt, bên mắt và ngưỡng của mắt đó. Người kiểm dùng cờ để đối chiếu nhãn với landmark và hình ảnh. [Bảng mã quy tắc](../docs/ma-quy-tac.md)
4. **Ràng buộc.** Tính EAR từ bảng tọa độ bằng thư viện chuẩn và hàm dùng chung của repo. Chỉ cung cấp schema và dữ liệu mô phỏng cho AI. Quy tắc không cần đọc ảnh/video, truy cập đáp án hay gắn điều kiện vào tên clip hoặc vị trí lỗi. Mẫu nộp ghi “dưới 15 dòng mỗi quy tắc”. Hàm đã triển khai dài **17 dòng vật lý** tính cả khai báo hàm và lời gọi trải trên hai dòng. Phần tính EAR dùng thư viện chuẩn, còn module QC chung có import NumPy và Pillow cho các quy tắc khác. [Mẫu của trường](../mau/prompt_ai.md)

## Thử trước khi tin

**Kết quả chạy TODO-4: 5 đoạn sai sinh đúng 5 cờ, 5 đoạn đối chứng sinh 0 cờ.** Mỗi ca chạy độc lập với danh sách cờ rỗng. Kiểm tra đồng thời số cờ, mã quy tắc, clip, bên mắt, khoảng frame và các trường phân loại.

Mỗi ca có 20 frame đánh số 0–19, một nhóm mặt và hai mắt. Bộ dựng landmark của repo đặt hai khóe cách nhau 20 px và mỗi cặp mí cách nhau `2h` px, nên EAR của mắt mô phỏng bằng `h/10`. Mỗi ca chỉ thay đổi một mắt trong đoạn chỉ định. Mắt còn lại giữ nguyên ở mức mở. Các giá trị EAR dưới đây mô tả hình học đầu vào; engine nhận tọa độ điểm và tự tính EAR, trung vị và cờ.

| Ca | Dữ liệu mô phỏng | Kỳ vọng | Thực tế |
|---|---|---|---|
| S1 | Mắt trái, EAR mở 0,50; giảm còn 0,10 ở frame 0–4, nhãn open | 1 cờ trái, 0–4 | 1 cờ trái, `0-4` |
| S2 | Mắt phải, EAR mở 0,50; giảm còn 0,15 ở frame 7–12, nhãn open | 1 cờ phải, 7–12 | 1 cờ phải, `7-12` |
| S3 | Mắt trái có mức mở thấp 0,10; giảm còn 0,02 ở frame 3–7, dưới ngưỡng riêng 0,045 | 1 cờ trái, 3–7 | 1 cờ trái, `3-7` |
| S4 | Mắt phải, EAR mở 0,50; đạt 0,224 ở frame 8–12, sát dưới ngưỡng 0,225 | 1 cờ phải, 8–12 | 1 cờ phải, `8-12` |
| S5 | Mắt trái, EAR mở 0,50; giảm còn 0,10 ở frame 15–19, đoạn kết thúc ngay tại cuối clip | 1 cờ trái, 15–19 | 1 cờ trái, `15-19` |
| H1 | Cả hai mắt mở ổn định ở EAR 0,10 suốt clip, ngưỡng riêng 0,045 | 0 cờ | 0 cờ |
| H2 | Mắt trái, EAR mở 0,50; giảm còn 0,10 trong đúng 4 frame (6–9) | 0 cờ | 0 cờ |
| H3 | Mắt phải, EAR mở 0,50; bằng đúng ngưỡng 0,225 trong 5 frame (5–9) | 0 cờ | 0 cờ |
| H4 | Mắt trái có EAR thấp ở 5–9; điểm 15 bị Occluded ở frame 7. Chỉ đo được hai đoạn 5–6 và 8–9 | 0 cờ | 0 cờ |
| H5 | Mắt phải có EAR thấp ở 2–7; các frame đó đều mang nhãn closed | 0 cờ | 0 cờ |

“Hợp lệ” trong bảng chỉ xét điều kiện của TODO-4. Chẳng hạn, H4 có một landmark bị che đúng quy ước; việc bỏ qua phép đo thiếu điểm giúp tránh nối hai đoạn qua frame 7.

### Lệnh tái lập

Chạy từ thư mục gốc. Đoạn thử dùng các hàm dựng frame và landmark có sẵn trong [tests/test_rules.py](../tests/test_rules.py). Mỗi ca gọi trực tiếp `todo4_dms_ear` trong bộ nhớ.

```sh
PYTHONPATH=src:tests .venv/bin/python - <<'PY'
from unittest.mock import patch
import kiem_cabin as qc
from test_rules import face, frame, dms

# mã, mắt, h mở, h trong đoạn, frame đầu/cuối, biến thể, khoảng cờ kỳ vọng
cases = [
    ("S1", "mattrai", 5, 1,    0,  4, "open",   "0-4"),
    ("S2", "matphai", 5, 1.5,  7, 12, "open",   "7-12"),
    ("S3", "mattrai", 1, 0.2,  3,  7, "open",   "3-7"),
    ("S4", "matphai", 5, 2.24, 8, 12, "open",   "8-12"),
    ("S5", "mattrai", 5, 1,   15, 19, "open",   "15-19"),
    ("H1", "mattrai", 1, 1,    0, 19, "open",   None),
    ("H2", "mattrai", 5, 1,    6,  9, "open",   None),
    ("H3", "matphai", 5, 2.25, 5,  9, "open",   None),
    ("H4", "mattrai", 5, 1,    5,  9, "che",    None),
    ("H5", "matphai", 5, 1,    2,  7, "closed", None),
]
for name, eye, base, h, start, end, variant, expected in cases:
    rows = [frame(n) for n in range(20)]
    points = [face(base) for _ in rows]
    for n in range(start, end + 1):
        for p, changed in zip(points[n], face(h)):
            if p["skeleton"] == eye:
                p["y"] = changed["y"]
            if variant == "che" and n == 7 and p["point_id"] == "15":
                p["occluded"] = "1"
        if variant == "closed":
            rows[n]["eye"] = "closed"
    with patch.object(qc, "FLAGS", []):
        qc.todo4_dms_ear(dms(rows, points))
        found = [(r["quy_tac"], r["vi_tri"]) for r in qc.FLAGS]
        assert found == ([("ear_vs_nhan", expected)] if expected else []), (name, found)
        for r in qc.FLAGS:
            assert (r["phan"], r["doi_tuong"], r["muc"], r["bai"]) == ("dms", "clip", "tb", "Bài 3")
            assert r["chi_tiet"].startswith(f"face {eye}:")
        print(name, len(found), found)
PY
```

## Phần code AI đã triển khai và chỉnh sửa

- Trong bản starter `5a1bdee`, hàm `todo4_dms_ear` có mô tả guideline và thân hàm là `pass`. Commit `605c3c7` bổ sung phép đo riêng từng mắt bằng `ear_mat`, tích lũy theo nhóm mặt trong từng clip và tính median từ các frame mở đủ điểm. Mốc 45% và độ dài tối thiểu 5 frame đã có trong yêu cầu ban đầu.
- Khi nối vào engine, `visible_face` lọc điểm thiếu tọa độ, Occluded hoặc Outside. `ear_mat` trả về `None` nếu thiếu một trong sáu điểm cần thiết hoặc hai khóe trùng nhau. `report_runs` gộp theo số frame thực nên một frame thiếu phép đo sẽ ngắt đoạn. Đây là các thay đổi đối chiếu được giữa starter và bản triển khai. Lịch sử lưu trong repo không cho thấy một phiên bản TODO-4 chạy với ngưỡng cố định 0,2 rồi mới đổi sang median.
- Commit `1c7553a` bổ sung unit test cho mức mở thấp, bất thường ở riêng một mắt và chuỗi frame đứt quãng. Trên CAB-L01, bước thêm EAR đưa tổng cờ từ 28 lên 30, số lỗi trúng riêng biệt vẫn là 17. Hai cờ EAR cho mắt trái và phải cùng rơi vào đoạn `142-159` đã có cờ từ kiểm tra sự kiện. [Mã TODO-4](../src/kiem_cabin.py) · [Các mốc chạy grader](ket-qua-qc.md) · [Report lô luyện](after/report_CAB-L01.csv)

## Giới hạn của quy tắc

Median phụ thuộc vào chất lượng nhãn `open` trong chính clip. Nếu phần lớn các frame này bị gán sai hoặc clip chỉ có rất ít phép đo dùng được, ngưỡng có thể quá thấp và bỏ lọt bất thường. Đoạn dưới 5 frame hoặc bị ngắt bởi điểm che khuất cũng có thể bị bỏ lọt. Với cả hai mắt cùng thỏa điều kiện, engine có thể sinh hai cờ cho cùng một đoạn.

EAR thấp có thể do mắt thực sự khép, lóa kính hoặc đặt sai landmark. Người kiểm cần xem frame và vị trí mí mắt để quyết định giữ nhãn, sửa nhãn mắt hay sửa điểm Bài 3. Kết quả 5/5 và 0/5 ở đây chỉ kiểm chứng hành vi của quy tắc trên các đoạn mô phỏng.
