"""xem.py — mở "ảnh" để người kiểm xác nhận cờ (máy gắn cờ, người nhìn ảnh mới quyết).

  python src/xem.py oms  lo/CAB-B01 21            -> xem_oms_21.png  (ảnh + box, mặt nạ dây, pose)
  python src/xem.py dms  lo/CAB-B01 cab_1003 160  -> xem_cab_1003_f160.png (frame + 50 điểm + nhãn frame)
  python src/xem.py ear  lo/CAB-B01 cab_1003      -> xem_cab_1003_ear.png (EAR/MAR theo thời gian + nhãn + sự kiện)

Cần: pillow; đọc frame video dùng opencv-python (nếu có) hoặc ffmpeg; biểu đồ dùng matplotlib.
Mẹo: lưu ảnh cắt (crop) vùng lỗi vào thư mục issue/ để đính kèm danh sách issue.
"""
import argparse, csv, json, os, subprocess
from functools import lru_cache
from io import BytesIO
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont
from cabin_chuan import ear_mat, mar, SKELETON

@lru_cache(maxsize=8)
def font(sz):
    for p in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf", "arial.ttf"):
        try: return ImageFont.truetype(p, sz)
        except OSError: pass
    return ImageFont.load_default()

MAU = {"person": (255, 140, 40), "child_seat": (80, 200, 255), "item": (255, 230, 60), "seatbelt": (240, 60, 200)}

def xem_oms(lo, img_id):
    img_id = int(img_id)
    with open(os.path.join(lo, "oms", "instances_default.json"), encoding="utf-8") as f:
        d = json.load(f)
    ten = {c["id"]: c["name"] for c in d["categories"]}
    im_info = next(i for i in d["images"] if i["id"] == img_id)
    anns = [a for a in d["annotations"] if a["image_id"] == img_id]
    pose = defaultdict(list)
    with open(os.path.join(lo, "oms", "pose_points.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if int(row["image_id"]) == img_id:
                pose[row["person_ann_id"]].append(row)
    im = render_oms(os.path.join(lo, "oms", "anh", im_info["file_name"]), anns, ten, pose)
    out = f"xem_oms_{img_id}.png"; im.save(out); print("->", out)


def render_oms(path, anns, ten, pose, seats=None, selected=()):
    with Image.open(path) as source:
        im = source.convert("RGB")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    do = ImageDraw.Draw(ov)
    f = font(18)
    for name, bounds in (seats or {}).items():
        do.rectangle(bounds, outline=(95, 207, 255, 190), width=2)
        do.text((bounds[0]+4, bounds[1]+4), name, font=f, fill="white", stroke_width=2, stroke_fill="black")
    for a in anns:
        c = ten[a["category_id"]]
        if c == "seatbelt":
            for poly in a["segmentation"]:
                do.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=MAU[c] + (90,), outline=MAU[c] + (255,))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"); dr = ImageDraw.Draw(im)
    for a in anns:
        c = ten[a["category_id"]]; x, y, w, h = a["bbox"]; at = a.get("attributes", {})
        if c == "seatbelt":
            dr.text((x, y - 18), f"#{a['id']} {at.get('part')} {at.get('seat')}", fill=MAU[c], font=f); continue
        dr.rectangle([x, y, x + w, y + h], outline=MAU[c], width=3)
        txt = f"#{a['id']} {c} {at.get('seat','?')}"
        if c == "person": txt += f" {at.get('age','?')} {at.get('belt','?')}"
        dr.text((x + 3, y + 3), txt, fill=MAU[c], font=f)
    # The selected annotation gets a white outer box, including seatbelt masks.
    for a in anns:
        if a["id"] in selected:
            x, y, w, h = a["bbox"]
            dr.rectangle((x-2, y-2, x+w+2, y+h+2), outline="white", width=2)
    for pid, pts in pose.items():
        coords = {int(r["point"]): (float(r["x"]), float(r["y"])) for r in pts
                  if r["x"] and r["y"] and r["outside"] == "0"}
        for a, b in ((1,2),(1,3),(2,4),(3,5),(6,7),(6,8),(8,10),(7,9),(9,11),
                     (6,12),(7,13),(12,13),(12,14),(14,16),(13,15),(15,17)):
            if a in coords and b in coords:
                dr.line([coords[a], coords[b]], fill=(200,210,215), width=2)
        for r in pts:
            if int(r["point"]) not in coords: continue
            x, y = float(r["x"]), float(r["y"]); p = int(r["point"])
            col = (60, 255, 120) if p % 2 else (255, 80, 80)          # lẻ = L (xanh), chẵn = R (đỏ)
            if p == 1: col = (255, 255, 255)
            if r["occluded"] == "1": dr.ellipse([x - 6, y - 6, x + 6, y + 6], outline=col, width=2)
            else: dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=col)
            dr.text((x + 6, y - 8), str(p), fill=col, font=font(14))
        if pts and pts[0]["scope"]: dr.text((10, 40), f"#{pid}: {pts[0]['scope']}", fill=(255, 255, 0), font=f)
    dr.text((10, im.size[1] - 26), "pose: xanh = L (số lẻ, trái ảnh)   đỏ = R (số chẵn)   vòng rỗng = Occluded", fill=(255, 255, 255), font=f)
    return im

def doc_frame(video, frame):
    if frame < 0:
        raise ValueError(f"Frame phải từ 0 trở lên, nhận {frame}")
    try:
        import cv2
    except ImportError:
        cv2 = None
    if cv2 is not None:
        cap = cv2.VideoCapture(os.fspath(video))
        try:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame)
            ok, pixels = cap.read()
            if ok:
                return Image.fromarray(cv2.cvtColor(pixels, cv2.COLOR_BGR2RGB))
        finally:
            cap.release()
    try:
        result = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-i", os.fspath(video), "-vf",
             f"select=eq(n\\,{frame})", "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "pipe:1"],
            capture_output=True,
        )
    except FileNotFoundError as exc:
        raise ValueError("Cần OpenCV đọc được clip hoặc ffmpeg có trong PATH.") from exc
    if result.returncode or not result.stdout:
        details = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"Không đọc được frame {frame} trong {video}" + (f" ({details})" if details else ""))
    with Image.open(BytesIO(result.stdout)) as decoded:
        return decoded.convert("RGB")

def xem_dms(lo, clip, frame):
    frame = int(frame)
    im = doc_frame(os.path.join(lo, "dms", "video", clip + ".mp4"), frame)
    with open(os.path.join(lo, "dms", "frames.csv"), encoding="utf-8") as f:
        fr = next(r for r in csv.DictReader(f) if r["clip"] == clip and int(r["frame"]) == frame)
    with open(os.path.join(lo, "dms", "face_points.csv"), encoding="utf-8") as f:
        points = [r for r in csv.DictReader(f) if r["clip"] == clip and int(r["frame"]) == frame]
    im = render_dms(im, fr, points)
    out = f"xem_{clip}_f{frame}.png"; im.save(out); print("->", out)


def render_dms(im, fr, points):
    dr = ImageDraw.Draw(im); f = font(20)
    dr.rectangle([float(fr["face_x1"]), float(fr["face_y1"]), float(fr["face_x2"]), float(fr["face_y2"])], outline=(80, 200, 255), width=2)
    for r in points:
        if not r["x"] or not r["y"] or r["outside"] == "1":
            continue
        x, y = float(r["x"]), float(r["y"]); p = int(r["point_id"])
        col = (60, 255, 120) if r["skeleton"].endswith("trai") else ((255, 80, 80) if r["skeleton"].endswith("phai") else (255, 230, 60))
        if r["occluded"] == "1": dr.ellipse([x - 4, y - 4, x + 4, y + 4], outline=col, width=2)
        else: dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=col)
        dr.text((x + 4, y - 12), str(p), fill=col, font=font(12))
    dr.text((10, 44), f"eye={fr['eye']} mouth={fr['mouth']} head={fr['head']} gaze={fr['gaze']}", fill=(255, 255, 0), font=f)
    dr.text((10, im.size[1] - 30), "xanh = ...trai (trái ẢNH)   đỏ = ...phai   vàng = mũi, môi   vòng rỗng = Occluded", fill=(255, 255, 255), font=f)
    return im

def xem_ear(lo, clip):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fr = [r for r in csv.DictReader(open(os.path.join(lo, "dms", "frames.csv"), encoding="utf-8")) if r["clip"] == clip]
    pts = defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(lo, "dms", "face_points.csv"), encoding="utf-8")):
        if r["clip"] == clip and r["x"] != "" and r["outside"] == "0":
            pts[int(r["frame"])][int(r["point_id"])] = (float(r["x"]), float(r["y"]))
    n = len(fr); xs = list(range(n))
    et = [ear_mat(pts[i], "mattrai") for i in xs]; ep = [ear_mat(pts[i], "matphai") for i in xs]; mr = [mar(pts[i]) for i in xs]
    fig, ax = plt.subplots(3, 1, figsize=(13, 7), sharex=True, gridspec_kw={"height_ratios": [3, 2, 1.2]})
    ax[0].plot(xs, [v if v is not None else float("nan") for v in et], label="EAR mattrai (14–21)")
    ax[0].plot(xs, [v if v is not None else float("nan") for v in ep], label="EAR matphai (22–29)")
    ax[0].legend(loc="upper right"); ax[0].set_ylabel("EAR")
    ax[1].plot(xs, [v if v is not None else float("nan") for v in mr], color="purple"); ax[1].set_ylabel("MAR (môi trong)")
    mau = {"open": "#d9f2d9", "half": "#ffe9a8", "closed": "#f4a6a6", "occluded": "#cccccc"}
    for i, r in enumerate(fr):
        ax[2].axvspan(i - 0.5, i + 0.5, ymin=0.5, ymax=1, color=mau.get(r["eye"], "black"), lw=0)
        ax[2].axvspan(i - 0.5, i + 0.5, ymin=0, ymax=0.5, color={"yawn": "#b48ee0", "talk": "#cfe3ff"}.get(r["mouth"], "white"), lw=0)
    ax[2].set_yticks([0.25, 0.75]); ax[2].set_yticklabels(["mouth", "eye"])
    for r in csv.DictReader(open(os.path.join(lo, "dms", "events.csv"), encoding="utf-8")):
        if r["clip"] == clip:
            s, e = sorted((int(r["start"]), int(r["end"])))
            for a in ax[:2]: a.axvspan(s, e, color="orange", alpha=0.15)
            ax[0].text(s, ax[0].get_ylim()[1] * 0.95, f"{r['event']} (dòng {r['row']})", fontsize=8)
    ax[2].set_xlabel("frame (30 fps)"); fig.suptitle(clip); fig.tight_layout()
    out = f"xem_{clip}_ear.png"; fig.savefig(out, dpi=110); print("->", out)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Xuất ảnh và biểu đồ kiểm cờ Cabin QC.")
    commands = parser.add_subparsers(dest="kind", required=True)
    oms = commands.add_parser("oms")
    oms.add_argument("lot")
    oms.add_argument("image_id", type=int)
    dms = commands.add_parser("dms")
    dms.add_argument("lot")
    dms.add_argument("clip")
    dms.add_argument("frame", type=int)
    ear = commands.add_parser("ear")
    ear.add_argument("lot")
    ear.add_argument("clip")
    args = parser.parse_args()
    try:
        if args.kind == "oms":
            xem_oms(args.lot, args.image_id)
        elif args.kind == "dms":
            xem_dms(args.lot, args.clip, args.frame)
        else:
            xem_ear(args.lot, args.clip)
    except (OSError, ValueError, StopIteration) as error:
        parser.exit(2, f"Không thể xuất ảnh: {str(error) or 'không có ảnh hoặc nhãn tương ứng'}\n")
