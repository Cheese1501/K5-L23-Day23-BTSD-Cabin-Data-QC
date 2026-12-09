"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2.

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

"""
import argparse
import csv
import json
import os
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM,
                         MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, doc_coco)

EVENT_LABELS = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    with open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8") as f:
        L["muc_tieu"] = json.load(f)
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    with open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8") as f:
        L["vung_ghe"] = json.load(f)["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    for r in L["manifest"]:
        for field in ("file", "ghi_chu"):
            value = r[field]
            if re.search(r"(?<![a-zA-Z])[A-Z][a-z]+_[A-Z][a-z]+", value):
                flag("hoso", r["file"], field, "danh_tinh_ten", "cao", "Ô 2", "Mẫu tên riêng")
            if re.search(r"\bGPS\b", value, re.I) and has_coordinates(value):
                flag("hoso", r["file"], field, "danh_tinh_gps", "cao", "Ô 2", "Cặp tọa độ GPS")


def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in SU_KIEN:
                flag("dms", clip, f"{min(s,t)}-{max(s,t)}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"Loại sự kiện ngoài danh mục: {ten}")
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                field, label = EVENT_LABELS[ten]
                counts = Counter(r[field] for r in L["frames"].get(clip, []) if s <= int(r["frame"]) <= t)
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS",
                     f"dòng {e['row']}: {ten} {t-s+1} frame; {field} kỳ vọng {label}, quan sát {dict(counts)}")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# QUY TẮC BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    ticks = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for row in L["manifest"]:
        if row["source"] != "real":
            continue
        cid = row["consent_id"]
        form = L["phieu"].get(cid)
        if not cid:
            rule, detail = "thieu_phieu", "Thiếu mã phiếu"
        elif form is None:
            rule, detail = "phieu_khong_ton_tai", f"Không tìm thấy phiếu {cid}"
        elif form["person_id"] != row["person_id"] or row["person_id"] not in L["nguoi"]:
            rule, detail = "phieu_sai_nguoi", f"Đối chiếu người tham gia với phiếu {cid}"
        else:
            issues = [k for k in ticks if form[k] != "1"]
            if form["nguoi_tick"] != "nguoi_tham_gia":
                issues.append("nguoi_tick")
            if form["trang_thai"] != "hieu_luc":
                issues.append("trang_thai")
            if not issues:
                continue
            rule, detail = "phieu_khong_hop_le", f"Kiểm tra {cid}: {', '.join(issues)}"
        flag("hoso", row["file"], "consent_id", rule, "cao", "Ô 2", detail)

def todo2_hoso_chia_tap_ma_tran(L):
    splits, cells = defaultdict(set), defaultdict(set)
    for r in L["manifest"]:
        file, pid = r["file"], r["person_id"]
        split = L["chia_tap"].get(file)
        if r["source"] in {"synth", "synthetic"} and split == "test":
            flag("hoso", file, "split", "synth_trong_test", "cao", "Ô 3", "Synthetic nằm trong test")
        if r["source"] == "real" and pid:
            if split:
                splits[pid].add(split)
            if pid in L["nguoi"]:
                cells[L["nguoi"][pid]["phu_kien"], r["light"]].add(file)
    for pid, values in splits.items():
        if len(values) > 1:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", ", ".join(sorted(values)))
    target = L["muc_tieu"]
    for accessory in target["hang"]:
        for light in target["cot"]:
            count = len(cells[accessory, light])
            if count < target["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{accessory}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{count} clip thật / mục tiêu {target['muc_tieu_moi_o']}")

def report_runs(clip, frames, rule, detail, bai="DMS", minimum=1, level="tb"):
    for start, end in gop_frame(frames):
        if end - start + 1 >= minimum:
            flag("dms", clip, f"{start}-{end}", rule, level, bai, detail)


def todo3_dms_su_kien_vs_frame(L):
    for clip, rows in L["frames"].items():
        frames = {int(r["frame"]): r for r in rows}
        for field, allowed in GIA_TRI.items():
            report_runs(clip, [f for f, r in frames.items() if r[field] not in allowed],
                        "gia_tri_khong_hop_le", f"{field} ngoài tập giá trị")
        for event, (field, label) in EVENT_LABELS.items():
            spans = [(int(e["start"]), int(e["end"])) for e in L["events"].get(clip, []) if e["event"] == event]
            for start, end in spans:
                # Invalid durations are reported once, with label counts, by dms_bang_su_kien.
                if end-start+1 < SO_FRAME_TOI_THIEU[event]:
                    continue
                observed = {f: r[field] for f, r in frames.items() if start <= f <= end}
                open_frames = [f for f, value in observed.items() if value == "open"]
                low_support = sum(v == label for v in observed.values()) * 2 < end-start+1
                mismatch = bool(open_frames) if event == "eyes_closed" else low_support
                if not mismatch:
                    continue
                detail = ("eye=open trong eyes_closed" if event == "eyes_closed"
                          else f"Dưới nửa đoạn có {field}={label}")
                if event == "eyes_closed":
                    report_runs(clip, open_frames, "su_kien_vs_frame", detail)
                else:
                    flag("dms", clip, f"{start}-{end}", "su_kien_vs_frame", "tb", "DMS", detail)
            for (a, b), (c, d) in combinations(spans, 2):
                if max(a, c) <= min(b, d):
                    flag("dms", clip, f"{max(a,c)}-{min(b,d)}", "chong_lan", "tb", "DMS", event)
            for a, b in gop_frame([f for f, r in frames.items() if r[field] == label]):
                n = b-a+1
                # A reversed interval already has a structural flag. Use its extent only
                # to avoid claiming that the corresponding event is absent as well.
                if n >= SO_FRAME_TOI_THIEU[event] and not any(
                    2*(min(b, max(s,t))-max(a, min(s,t))+1) >= n for s,t in spans
                ):
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "tb", "DMS",
                         f"{n} frame {field}={label} thiếu sự kiện phủ ít nhất một nửa")

def visible(row):
    return row["outside"] == row["occluded"] == "0" and row["x"] != "" and row["y"] != ""


def face_groups(L, clip, frame):
    groups = defaultdict(list)
    for p in L["diem"].get((clip, frame), []):
        groups[p["group"]].append(p)
    return groups


def xy(row):
    return float(row["x"]), float(row["y"])


def visible_face(points):
    return {int(p["point_id"]): xy(p) for p in points if visible(p)}


def todo4_dms_ear(L):
    for clip, rows in L["frames"].items():
        series = defaultdict(dict)
        for r in rows:
            if r["eye"] != "open":
                continue
            frame = int(r["frame"])
            for group, points in face_groups(L, clip, frame).items():
                coords = visible_face(points)
                for eye in EAR_DIEM:
                    value = ear_mat(coords, eye)
                    if value is not None:
                        series[group, eye][frame] = value
        for (group, eye), values in series.items():
            threshold = 0.45 * statistics.median(values.values())
            report_runs(clip, [f for f,v in values.items() if v < threshold], "ear_vs_nhan",
                        f"{group} {eye}: eye=open, EAR < {threshold:.3f}", "Bài 3", minimum=5)

def reversed_parts(coords):
    swapped = []
    for part in ("mat", "longmay"):
        left, right = ([coords[i][0] for i in SKELETON[part+side] if i in coords]
                       for side in ("trai", "phai"))
        if left and right and statistics.mean(left) > statistics.mean(right):
            swapped.append(part)
    return swapped


def todo5_bai3_cau_truc(L):
    for clip, rows in L["frames"].items():
        findings = defaultdict(list)
        for row in rows:
            frame = int(row["frame"])
            groups = face_groups(L, clip, frame) or {"?": []}
            for group, pts in groups.items():
                ids = [int(p["point_id"]) for p in pts]
                def record(rule, detail):
                    findings[rule, group, detail].append(frame)
                if len(set(ids)) < len(ids):
                    record("trung_point_id", "ID điểm lặp")
                absent = set(SKELETON) - {p["skeleton"] for p in pts}
                if absent:
                    record("thieu_skeleton", ", ".join(sorted(absent)))
                if any(p["occluded"] == p["outside"] == "1" for p in pts):
                    record("occ_va_out", "Điểm có cả Occluded và Outside")
                coords = visible_face(pts)
                for part in reversed_parts(coords):
                    record("dao_trai_phai", part)
        for (rule, group, detail), frames in findings.items():
            report_runs(clip, frames, rule, f"{group}: {detail}", "Bài 3")

def annotations(L, anns, category):
    return [a for a in anns if L["ten_lop"][a["category_id"]] == category]


def oms_flag(img, anns, rule, bai, detail, level="cao"):
    position = "ann=" + ";".join(str(a["id"]) for a in anns)
    flag("oms", img, position, rule, level, bai, detail)


def seat(a):
    return a["attributes"].get("seat")


def diagonal(a):
    return a["attributes"].get("part") == "diagonal" and any(
        len(poly) >= 6 for poly in a["segmentation"])


def todo6_bai2_mat_na(L):
    sizes = {i["id"]: (i["width"], i["height"]) for i in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        belts = annotations(L, anns, "seatbelt")
        people = annotations(L, anns, "person")
        masks = {}
        for belt in belts:
            mask = Image.new("1", sizes[img])
            draw = ImageDraw.Draw(mask)
            for poly in belt["segmentation"]:
                if len(poly) >= 6:
                    draw.polygon(poly, fill=1)
            masks[belt["id"]] = np.asarray(mask)
        for person in people:
            pose = L["pose"].get(person["id"], {})
            physical_seat = hip_seat(L, pose) or seat(person)
            diagonals = [b for b in belts if seat(b) == physical_seat and diagonal(b)]
            if seat(person) and person["attributes"].get("belt") == "fastened" and not diagonals:
                oms_flag(img, [person], "thieu_mat_na", "Bài 2", "Ghế thiếu mask diagonal")
            for belt in (b for b in belts if diagonal(b)):
                mask = masks[belt["id"]]
                for wrist in (10, 11):
                    if wrist not in pose or not visible(pose[wrist]):
                        continue
                    x, y = map(round, xy(pose[wrist]))
                    if 0 <= x < mask.shape[1] and 0 <= y < mask.shape[0] and mask[y, x]:
                        oms_flag(img, [belt, person], "mat_na_phu_tay", "Bài 2", f"Mask chứa cổ tay {wrist}")
                        break
        areas = {k: m.sum() for k, m in masks.items()}
        for a, b in combinations(belts, 2):
            i, j = a["id"], b["id"]
            smaller = min(areas[i], areas[j])
            if smaller and np.count_nonzero(masks[i] & masks[j]) > 0.30 * smaller:
                oms_flag(img, [a,b], "mat_na_trung", "Bài 2", "Giao >30% diện tích mask nhỏ hơn")

def todo7_bai4_pose(L):
    for img, anns in L["anh"].items():
        for person in annotations(L, anns, "person"):
            pose = L["pose"].get(person["id"], {})
            if not pose:
                oms_flag(img, [person], "thieu_pose", "Bài 4", "Thiếu skeleton")
                continue
            if any(p["occluded"] == p["outside"] == "1" for p in pose.values()):
                oms_flag(img, [person], "pose_occ_out", "Bài 4", "Điểm có cả Occluded và Outside")
            seen = {i: xy(p) for i,p in pose.items() if visible(p)}
            if (len(seen) < NGUONG_POSE_VISIBLE and seen.keys() & set(MOC_DAU)
                    and not any(p["scope"] == "UNCERTAIN_SCOPE" for p in pose.values())):
                oms_flag(img, [person], "pose_thieu_scope", "Bài 4", f"{len(seen)} điểm Visible, kiểm scope")
            for right, left in ((6,7), (12,13)):
                if right in seen and left in seen and seen[left][0] > seen[right][0]:
                    oms_flag(img, [person], "pose_dao_lr", "Bài 4", f"Thứ tự ngang của {left}/{right}")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
COORDINATES = re.compile(r"(?<![\w.])([+-]?\d{1,2}\.\d+)\s*[,;]\s*([+-]?\d{1,3}\.\d+)(?![\w.])")
SURNAME = r"nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|dinh"
NAME = re.compile(r"(?<![a-z])(?:" + SURNAME + r")(?:[._ -][a-z]{2,}){2}(?![a-z0-9])")
PLATE = re.compile(r"(?<![A-Z0-9])\d{2}[A-Z]{1,2}\d?[- ]?\d{3}\.?\d{2}(?![A-Z0-9])", re.I)


def has_coordinates(value):
    return any(abs(float(lat)) <= 90 and abs(float(lon)) <= 180
               for lat, lon in COORDINATES.findall(value))


def tuychon_danh_tinh_nang_cao(L):
    for r in L["manifest"]:
        for field in ("file", "ghi_chu"):
            value = r[field]
            folded = unicodedata.normalize("NFD", value.lower().replace("đ", "d"))
            folded = "".join(c for c in folded if not unicodedata.combining(c))
            if NAME.search(folded) and not re.search(r"(?<![a-zA-Z])[A-Z][a-z]+_[A-Z][a-z]+", value):
                flag("hoso", r["file"], field, "danh_tinh_ten_nang_cao", "cao", "Ô 2", "Mẫu họ tên")
            if has_coordinates(value) and not re.search(r"\bGPS\b", value, re.I):
                flag("hoso", r["file"], field, "danh_tinh_gps_nang_cao", "cao", "Ô 2", "Cặp tọa độ")
            if PLATE.search(value):
                flag("hoso", r["file"], field, "danh_tinh_bien_so", "cao", "Ô 2", "Mẫu biển số")

def tuychon_dms_mar_kich_ban(L):
    scenarios = {Path(r["file"]).stem: r["scenario"] for r in L["manifest"]}
    for clip, rows in L["frames"].items():
        high = defaultdict(list)
        for row in rows:
            if row["mouth"] not in ("closed", "talk"):
                continue
            f = int(row["frame"])
            for group, pts in face_groups(L, clip, f).items():
                value = mar(visible_face(pts))
                if value is not None and value >= 0.60:
                    high[group].append(f)
        for group, frames in high.items():
            report_runs(clip, frames, "mar_vs_nhan", f"{group}: MAR ≥0.60, kiểm nhãn miệng",
                        "Bài 3", minimum=10)
        scenario = L["kich_ban"].get(scenarios.get(clip))
        if not scenario or not scenario["su_kien_ky_vong"]:
            continue
        expected = Counter()
        spec = scenario["su_kien_ky_vong"]
        if spec != "-":
            for entry in spec.split(";"):
                event, count = entry.split("=")
                expected[event.strip()] = int(count)
        actual = Counter(e["event"] for e in L["events"].get(clip, []))
        if actual != expected:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS",
                 f"Kỳ vọng {dict(expected)}, đã gán {dict(actual)}")

def hip_seat(L, pose):
    if not all(i in pose and visible(pose[i]) for i in (12, 13)):
        return None
    x, y = map(statistics.mean, zip(xy(pose[12]), xy(pose[13])))
    seats = [s for s,(l,t,r,b) in L["vung_ghe"].items() if l <= x <= r and t <= y <= b]
    return seats[0] if len(seats) == 1 else None


def unsupported_belt(person, pose, diagonals):
    return (person["attributes"].get("belt") == "fastened" and not diagonals
            and all(i in pose and not visible(pose[i]) for i in (6, 7)))


def tuychon_oms_nang_cao(L):
    for img, anns in L["anh"].items():
        people = annotations(L, anns, "person")
        belts = annotations(L, anns, "seatbelt")
        for person in people:
            pose = L["pose"].get(person["id"], {})
            hip = hip_seat(L, pose)
            if hip and seat(person) and hip != seat(person):
                oms_flag(img, [person], "seat_theo_hong", "Bài 1", f"Hông ở {hip}, nhãn {seat(person)}")
            masks = [b for b in belts if diagonal(b) and seat(b) == (hip or seat(person))]
            if unsupported_belt(person, pose, masks):
                oms_flag(img, [person], "belt_khong_can_cu", "Bài 1", "Cả hai vai bị khuất, thiếu dây chéo")
        for chair in annotations(L, anns, "child_seat"):
            x, y, w, h = chair["bbox"]
            children = []
            for person in people:
                px, py, pw, ph = person["bbox"]
                if x <= px+pw/2 <= x+w and y <= py+ph/2 <= y+h:
                    if person["attributes"].get("age") == "child":
                        children.append(person)
                    if seat(person) and seat(chair) and seat(person) != seat(chair):
                        oms_flag(img, [person, chair], "ghe_tre_lech", "Bài 1", "Box trong ghế có nhãn seat khác")
            if not children:
                oms_flag(img, [chair], "ghe_tre_khong_tre", "Bài 1", "Ghế trống hay thiếu box trẻ?", "thap")

def tuychon_bai3_vi_tri(L):
    for clip, rows in L["frames"].items():
        findings, previous = defaultdict(list), {}
        for row in rows:
            f = int(row["frame"])
            x1, y1, x2, y2 = (float(row[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            width = x2 - x1
            if width <= 0 or y2 <= y1:
                continue
            for group, pts in face_groups(L, clip, f).items():
                coords = visible_face(pts)
                placed = [xy(p) for p in pts if p["outside"] == "0" and p["x"] and p["y"]]
                if any(not (x1 <= x <= x2 and y1 <= y <= y2) for x,y in placed):
                    findings["diem_ngoai_hop", group].append(f)
                # Compare common landmarks relative to the face, removing box translation and scale.
                normalized = {i: ((x-x1)/width, (y-y1)/width) for i,(x,y) in coords.items()}
                last_frame, last = previous.get(group, (None, {}))
                if last_frame == f-1:
                    swapped = set(reversed_parts(normalized)) | set(reversed_parts(last))
                    for name, ids in SKELETON.items():
                        if any(name.startswith(part) for part in swapped):
                            continue
                        shared = [i for i in ids if i in normalized and i in last]
                        if len(shared)*2 < len(ids):
                            continue
                        dx, dy = (statistics.median(normalized[i][axis]-last[i][axis] for i in shared)
                                  for axis in (0,1))
                        if dx*dx+dy*dy > 0.1**2:
                            findings["nhay_diem", group].append(f)
                            break
                previous[group] = (f, normalized)
                regions = (SKELETON["mattrai"]+SKELETON["matphai"], SKELETON["songmui"], SKELETON["moingoai"])
                heights = [[coords[i][1] for i in ids if i in coords] for ids in regions]
                if row["head"] == "front" and all(heights):
                    eye, nose, mouth = map(statistics.median, heights)
                    if not eye < nose < mouth:
                        findings["thu_tu_doc", group].append(f)
        for (rule, group), frames in findings.items():
            detail = {"nhay_diem": "Skeleton dịch >10% bề rộng mặt", "thu_tu_doc": "Kiểm thứ tự mắt/mũi/miệng",
                      "diem_ngoai_hop": "Điểm có tọa độ ngoài box mặt"}[rule]
            report_runs(clip, frames, rule, f"{group}: {detail}", "Bài 3", level="thap")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    FLAGS.clear()
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
