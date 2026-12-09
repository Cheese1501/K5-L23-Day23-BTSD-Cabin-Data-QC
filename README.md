# Day 23 · GĐ2 — Thực hành: kiểm chéo lô cabin CAB-B01 theo Bài 1–4

AI20K · L2–L3 · Section 6 Trong cabin. Buổi 4 giờ: lý thuyết + demo, rồi 60 phút thực hành trong lớp.
Phần còn lại là **Lab Assignment** làm theo nhóm. Xem [hướng dẫn nộp](SUBMISSION.md) về fork, hồ sơ và hạn LMS.

## Bối cảnh

Sáng thứ Năm, lô cabin mới về. Ba ô đầu của hồ sơ gói dữ liệu cabin (kịch bản, đồng ý, synthetic) đã có,
nhưng chưa ai kiểm lô. Việc của bạn hôm nay: **máy quét toàn bộ, người mở ảnh xem phần máy gắn cờ,
rồi điền ô 4 của hồ sơ và quyết định lô** (Release / Hold / Rework, như Day 7).

Lô này là bản thu nhỏ để học: dữ liệu và ảnh đều là **mô phỏng** (hình vẽ sơ đồ, không có người thật),
nhưng định dạng và quy ước nhãn giống hệt Day 21–22.

## Trong thư mục

```
src/cabin_chuan.py  quy ước nhãn của khoá (đọc trước!) + hàm EAR, MAR, runs
src/kiem_cabin.py   script QC của bạn: 4 phần có sẵn + TODO-1…7 + phần tuỳ chọn
src/cham_report.py  đối chiếu report với đáp án lô luyện
src/xem.py          mở ảnh/frame có vẽ nhãn để xác nhận cờ
mau/                mẫu issue list, prompt, tự chấm và báo cáo cá nhân
luyen/CAB-L01/      lô luyện (4 clip DMS, 16 ảnh OMS, 141 dòng manifest) + luyen/dap_an_CAB-L01.csv
report/team/        mẫu Ô 4 của nhóm và nơi nộp báo cáo cá nhân
lo/CAB-B01/         lô chấm (8 clip DMS, 40 ảnh OMS, 354 dòng manifest), không có đáp án
```

Mỗi lô gồm:

| Thư mục | Tệp | Nội dung |
|---|---|---|
| `hoso/` | `manifest.csv` | file, person_id, scenario, camera, light, source, consent_id (+ cột ghi_chu của bản nháp) |
| | `nguoi_tham_gia.csv` | person_id, nhóm tuổi, phụ kiện (kinh / khau_trang / khong), nguồn |
| | `phieu_dong_y.csv` | 6 ô tick, ai tick, trạng thái (hieu_luc / da_rut) |
| | `chia_tap.csv`, `kich_ban.csv`, `muc_tieu.json` | chia tập của team model; kịch bản + số sự kiện kỳ vọng; mục tiêu mỗi ô ma trận |
| `dms/` | `frames.csv` | mỗi frame: hộp mặt + eye, mouth, head, gaze, can_review (Day 21) |
| | `events.csv` | row, clip, event (yawn / eyes_closed / phone), start, end — 30 fps |
| | `face_points.csv` | Bài 3: 50 điểm mỗi frame, có occluded / outside, **trái/phải theo ảnh** |
| | `video/*.mp4` | "ảnh" để người kiểm mở xem, góc trên có số frame |
| `oms/` | `instances_default.json` | COCO 1.0 xuất từ CVAT: person, child_seat, item (Bài 1) + seatbelt (Bài 2) |
| | `pose_points.csv` | Bài 4: 17 điểm đánh số 1–17, L = trái ảnh = số lẻ; cột scope |
| | `so_do_ghe.json`, `anh/*.jpg` | vùng ghế S1–S5 trên ảnh camera trần; ảnh để xác nhận |

Những điểm khác với lab Day 22, đọc trước khi viết quy tắc OMS:

- **Camera khác, sơ đồ ghế khác.** Lab Day 22 dùng camera nhìn hàng ghế sau: không thấy S1, S2, và S3 nằm bên trái ảnh. Lô hôm nay dùng camera trần thấy cả 5 ghế; camera nhìn về phía sau nên **S1 (ghế lái) và S3 nằm bên phải ảnh**. Luôn lấy vùng ghế từ `so_do_ghe.json` của lô, không nhớ theo Day 22.
- **Cùng thuộc tính, khác định dạng tệp.** Lab Day 22 xuất "CVAT for images 1.1" (XML, hai task OMS và Pose). Lô hôm nay để nhãn OMS ở COCO 1.0 (như Day 5 GĐ1) và pose ở `pose_points.csv`, nối với box bằng `person_ann_id`. Lớp, seat, age, belt, can_review giữ nguyên nghĩa.
- **`can_review` của trẻ.** Đúng guideline Day 22, mọi box `age=child` đều bật `can_review=true`. Đó là hàng chờ người phụ trách xem, **không phải lỗi**, nên đừng cờ nó.
- Bài 4 (pose): vai 6/7 và hông 12/13 lấy số theo vị trí trên ảnh; khuỷu, cổ tay, gối, cổ chân đi theo vai/hông cùng tay, cùng chân, kể cả khi khoanh tay.
- Bài 2 (mặt nạ dây) học trong video Day 22; lab Day 22 chỉ thực hành box và pose. Hôm nay bạn chỉ **kiểm** mặt nạ bằng script, không vẽ.

## Bước 0 · Fork và clone

Một thành viên fork repo Student sau khi Coach mở bài, đặt fork ở chế độ public và đặt tên theo [hướng dẫn nộp](SUBMISSION.md). Cả nhóm clone URL HTTPS của fork và mở terminal ở thư mục gốc.

## Cài đặt

Dùng Python 3.10 trở lên. Tạo môi trường riêng và kích hoạt bằng lệnh tương ứng với terminal.

```sh
python -m venv .venv
```

- PowerShell dùng `.\.venv\Scripts\Activate.ps1`. Nếu PowerShell chặn kích hoạt, dùng `.\.venv\Scripts\python.exe` thay cho `python` trong các lệnh.
- Bash dùng `source .venv/bin/activate`.
- Cần FFmpeg trong PATH hoặc `python -m pip install opencv-python` để đọc video. Trên Colab, giải nén bản sao repo, vào đúng thư mục gốc và cài từ `requirements.txt` trước khi chạy các lệnh bằng `!python`.

```sh
python -m pip install -r requirements.txt
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
python src/xem.py ear luyen/CAB-L01 cab_9002
python src/xem.py dms luyen/CAB-L01 cab_9002 85
python src/xem.py oms luyen/CAB-L01 9
```

Bản gốc trên lô luyện có 30 cờ, precision bắt buộc khoảng 27% và recall bắt buộc khoảng 31%. Ba lệnh xem tạo ảnh PNG ở thư mục đang chạy.


## Trong lớp — 60 phút

| Phút | Việc |
|---|---|
| 0–10 | Giảng viên demo: chạy bản gốc trên lô luyện, đọc `cham_report`, mở 2 cờ bằng `xem.py` |
| 10–40 | Làm **TODO-3** (sự kiện ↔ nhãn frame) và **TODO-4** (EAR theo từng clip) trên lô luyện; chạy lại `cham_report` |
| 40–55 | Chạy trên `lo/CAB-B01`, mở 5 cờ DMS từ checker cơ bản và TODO-3/4, ghi 5 dòng `issue_list.csv` đủ 4 trường |
| 55–60 | Mỗi nhóm đọc precision / recall lô luyện, một ca "cờ đúng nhưng sửa khác chỗ" |

## Lab Assignment

1. Hoàn thành TODO-1 đến TODO-7 trong `src/kiem_cabin.py`. Sau khi làm TODO-1, bỏ lời gọi checker thiếu phiếu cơ bản trong `main()`. Dùng [bảng mã QC](docs/ma-quy-tac.md) và kiểm lô luyện với mục tiêu recall bắt buộc ≥80% và precision bắt buộc ≥70%.
2. Chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`.
3. Xác nhận ít nhất 20 cờ, gồm tất cả cờ OMS mức `cao` do script nhóm tạo ra và mẫu ở các phần còn lại. Điền `ket-qua/issue_list.csv` từ mẫu. Với OMS/DMS, lưu ảnh cắt hoặc ghi tọa độ. Với cờ hồ sơ, ghi tên bảng, khóa dòng và cột cần kiểm.
4. Điền Ô 4 trong `report/team/group_report.md`. Nêu máy quét gì, đã kiểm tay cách nào, phần còn lọt và quyết định lô kèm mã issue.
5. Nộp quy tắc nhờ AI viết trong `ket-qua/prompt_ai.md` theo mẫu, gồm prompt, 5 ca sai, 5 ca đúng và kết quả.
6. Mỗi thành viên đưa báo cáo cá nhân lên `report/team/`. Điền Ô 5 theo mẫu `mau/tu_cham.csv` và nộp riêng cho Coach qua LMS theo [hướng dẫn nộp](SUBMISSION.md#nộp-riêng-ô-5).

Xem [checkpoint](CHECKPOINTS.md), [quy định](RULES.md), [hướng dẫn nộp](SUBMISSION.md) và [rubric 100 điểm + 10 điểm cộng](RUBRIC.md).


## Năm điều dễ sai

1. **Trái/phải tính theo ảnh** — cả Bài 3 (mattrai 14–21 nằm bên trái ảnh) lẫn Bài 4 (L = số lẻ = bên trái ảnh).
2. **Synthetic không cần phiếu đồng ý** — cờ "thiếu phiếu" cho ảnh synthetic là cờ nhầm.
3. **Ngưỡng EAR theo từng người** — người đeo kính có EAR lúc mở thấp hơn; một ngưỡng chung sẽ cờ nhầm cả clip.
4. **Hai box cùng ghế chưa chắc sai** — trẻ trong ghế trẻ em (child_seat + person cùng seat) và người lớn bế trẻ là hợp lệ.
5. **Báo cáo là câu hỏi** — mở ảnh rồi mới quyết; đừng xoá hay sửa hàng loạt theo cờ.

## Góp ý bài lab

Trên form K5, mục cho Day 23 là **L3 · Day23**. Lớp L2 chọn theo hướng dẫn của Coach.

[Góp ý bài lab](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform)

## Kiểm duyệt CAB-B01 bằng Streamlit

Từ thư mục gốc, cài dependency một lần và khởi chạy bằng Python của môi trường ảo. Để trích frame DMS, dùng FFmpeg trong PATH (trên Mac có thể cài bằng `brew install ffmpeg`) hoặc OpenCV đã cài trong cùng môi trường.

```sh
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run src/kiem_duyet.py
```

Trên Windows, thay `.venv/bin/python` bằng `.venv\Scripts\python.exe`. Nếu chưa có FFmpeg trong PATH, cài thêm OpenCV để trích frame DMS:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt opencv-python
.\.venv\Scripts\python.exe -m streamlit run src/kiem_duyet.py
```

Mở [ứng dụng local](http://127.0.0.1:8501). Sau khi cài thư viện, ứng dụng chạy offline bằng CPU và mặc định dùng giao diện tối. Dùng **Settings → Theme** để chọn giao diện khác.

1. Chọn cờ trong hàng đợi. OMS mức cao đứng đầu. Dùng bộ lọc ở thanh bên hoặc mở **Thống kê toàn lô** để xem phân bố.
2. Với DMS, video mở ở giây chứa frame đã chọn. Thanh **Frame kiểm tra** trích đúng frame và hiển thị box, điểm mặt, EAR từng mắt và MAR. Với OMS, bật/tắt nhãn để so ảnh gốc với mask, box, pose và vùng ghế. Viền trắng đánh dấu các annotation của cờ.
3. Chọn **Đính kèm ảnh đang xem** để lưu PNG ở `ket-qua/issue/`, hoặc ghi tọa độ và quan sát. Với hồ sơ, ghi tên bảng, khóa dòng và cột vào ô bằng chứng. Điền điều khoản guideline, người xử lý, hành động và chọn quyết định. Bản nháp tự lưu khi rời ô nhập. Mở lại ứng dụng để tiếp tục từ dữ liệu ở `local/CAB-B01-reviews.sqlite3`.
4. **Xuất issue_list.csv** ghi lại `ket-qua/issue_list.csv` theo header của mẫu trường. Mỗi cờ có quyết định **Lỗi thật** hoặc **Cờ nhầm** kèm đủ thông tin được xuất một dòng. Quyết định **Cần xem thêm** được lưu trong hàng đợi. Hai bộ đếm theo dõi mốc 20 cờ và toàn bộ OMS mức cao, kể cả khi đang lọc. Có thể xuất tiến độ giữa chừng và xuất lại sau khi sửa.

Chạy bộ kiểm thử bằng `.venv/bin/python -m unittest discover -s tests -v`. Kiểm thử thao tác duyệt, đính kèm và xuất CSV sử dụng thư mục tạm riêng.

Trong tab **Kiểm tra ngoài cờ**, chọn mã mẫu có tên người được phân công. Seed 23 cố định 5 ảnh OMS, 10 frame DMS và 5 dòng manifest. DMS loại cả clip nếu có cờ cấp clip, đồng thời loại mỗi đoạn bị cờ cùng 3 frame ở hai đầu. Hồ sơ loại tệp bị cờ, các dòng liên quan qua người hoặc phiếu và ô ma trận bị cờ. Với mẫu DMS, video cung cấp ngữ cảnh và ảnh trích luôn giữ đúng frame được phân công. Bật/tắt lớp nhãn để đối chiếu với ảnh gốc.

Bấm **Lưu mẫu** trước khi chuyển mẫu. Tiến độ nằm trong `local/spot_check/` trên máy đang dùng. Chọn đính kèm khi lưu để xuất ảnh đang xem vào `ket-qua/spot_check/`. Nút **Xuất spot_check.csv** ghi đủ 20 mã mẫu vào `ket-qua/spot_check.csv`. Khi làm trên bốn máy, mỗi thành viên giữ bản xuất riêng và nhóm ghép các dòng do người tương ứng phụ trách theo mã mẫu. Bảng tổng hợp trong tab phản ánh tiến độ trên máy hiện tại.
