"""Local review state for CAB-B01. The QC report is a read-only input."""
import csv
import hashlib
import json
import os
import sqlite3
import tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path

REPORT_FIELDS = "phan doi_tuong vi_tri quy_tac muc bai chi_tiet".split()
STATUSES = {
    "chua_kiem": "Chưa kiểm", "dang_kiem": "Đang kiểm", "can_xem_them": "Cần xem thêm",
    "loi_that": "Lỗi thật", "co_nham": "Cờ nhầm",
}
FINAL = {"loi_that", "co_nham"}
FIELDS = {"decision", "evidence", "image", "guideline", "owner", "action"}


def load_flags(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != REPORT_FIELDS:
            raise ValueError("Header report khác schema QC.")
        flags = []
        repeats = Counter()
        for n, row in enumerate(reader, 1):
            if None in row or None in row.values():
                raise ValueError(f"Dòng report {n+1} sai số cột")
            digest = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
            repeats[digest] += 1
            flags.append(dict(row, key=f"{digest}-{repeats[digest]}", issue=f"I-{n:03}"))
        return flags


class Reviews:
    def __init__(self, root):
        self.root = Path(root)
        self.db = self.root / "local" / "CAB-B01-reviews.sqlite3"
        self.db.parent.mkdir(exist_ok=True)
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS reviews (
                key TEXT PRIMARY KEY, decision TEXT DEFAULT 'chua_kiem',
                evidence TEXT DEFAULT '', image TEXT DEFAULT '', guideline TEXT DEFAULT '',
                owner TEXT DEFAULT '', action TEXT DEFAULT '')""")

    def read(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.row_factory = sqlite3.Row
            return {row["key"]: dict(row) for row in db.execute("SELECT * FROM reviews")}

    def set(self, key, field, value):
        if field not in FIELDS or (field == "decision" and value not in STATUSES):
            raise ValueError("Trường kiểm duyệt không hợp lệ")
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute(f"""INSERT INTO reviews (key,{field}) VALUES (?,?)
                        ON CONFLICT(key) DO UPDATE SET {field}=excluded.{field}""", (key, value.strip()))

    def attach(self, flag, image, frame=None):
        if flag["phan"] == "hoso":
            raise ValueError("Hồ sơ dùng khóa dòng và tên cột.")
        suffix = f"-f{frame}" if frame is not None else ""
        digest = hashlib.sha256(image.tobytes()).hexdigest()[:16]
        path = Path("ket-qua/issue") / f"{flag['issue']}-{flag['key'][:12]}{suffix}-{digest}.png"
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as out:
            tmp = Path(out.name)
        try:
            image.save(tmp, format="PNG")
            tmp.replace(target)
            self.set(flag["key"], "image", path.as_posix())
        finally:
            tmp.unlink(missing_ok=True)

    def status(self, review):
        decision = review.get("decision", "chua_kiem")
        evidence = review.get("evidence") or (review.get("image") and
                                              (self.root / review["image"]).is_file())
        if decision in FINAL and not (evidence and all(review.get(k) for k in ("guideline","owner","action"))):
            return "dang_kiem"
        if decision == "chua_kiem" and any(review.get(k) for k in FIELDS - {"decision"}):
            return "dang_kiem"
        return decision

    def export(self, flags):
        rows = self.read()
        with (self.root / "mau/issue_list.csv").open(encoding="utf-8-sig", newline="") as template:
            header = next(csv.reader(template))
        target = self.root / "ket-qua/issue_list.csv"
        # Windows cannot rename or delete a file that is still open, so the temporary
        # file is closed before it replaces the target or is removed.
        with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8", dir=target.parent,
                                         delete=False) as f:
            tmp = Path(f.name)
        try:
            with tmp.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, header)
                writer.writeheader()
                count = 0
                for flag in flags:
                    r = rows.get(flag["key"], {})
                    if self.status(r) not in FINAL:
                        continue
                    img = r["image"] if r["image"] and (self.root / r["image"]).is_file() else ""
                    writer.writerow(dict(ma_issue=flag["issue"], phan=flag["phan"], doi_tuong=flag["doi_tuong"],
                        vi_tri=flag["vi_tri"], anh_cat_hoac_toa_do=img or r["evidence"],
                        bai_phien_ban_dieu_khoan=r["guideline"], quyet_dinh=r["decision"],
                        viec_can_lam=r["action"], nguoi_xu_ly=r["owner"], quy_tac_script=flag["quy_tac"],
                        ghi_chu=r["evidence"] if img else ""))
                    count += 1
                if not count and not target.exists():
                    raise ValueError("Chưa có cờ đã xác nhận đủ thông tin để xuất.")
                f.flush()
                os.fsync(f.fileno())
            tmp.replace(target)
        finally:
            tmp.unlink(missing_ok=True)
        return count


def high_oms(flag):
    return flag["phan"] == "oms" and flag["muc"] == "cao"


def progress(flags, statuses):
    done = sum(statuses[f["key"]] in FINAL for f in flags)
    priority = [f for f in flags if high_oms(f)]
    oms_done = sum(statuses[f["key"]] in FINAL for f in priority)
    return done, oms_done, len(priority), done >= 20 and oms_done == len(priority)


def dossier(lot, flag):
    obj, pos = flag["doi_tuong"], flag["vi_tri"]
    manifest = lot["manifest"]
    tables = {}
    if obj == "ma_tran":
        accessory, light = pos.split("|")
        matches = [r for r in manifest if r["source"] == "real" and r["light"] == light
                   and lot["nguoi"].get(r["person_id"], {}).get("phu_kien") == accessory]
        tables["muc_tieu.json"] = [dict(phu_kien=accessory, light=light,
            muc_tieu_moi_o=lot["muc_tieu"]["muc_tieu_moi_o"], so_clip=len({r["file"] for r in matches}))]
    else:
        matches = [r for r in manifest if obj in (r["file"],r["person_id"],r["consent_id"])]
    tables["manifest.csv"] = matches
    people = {r["person_id"] for r in matches}
    tables["nguoi_tham_gia.csv"] = [r for k,r in lot["nguoi"].items() if k in people]
    if pos == "consent_id":
        forms = {r["consent_id"] for r in matches}
        tables["phieu_dong_y.csv"] = [r for k,r in lot["phieu"].items() if k in forms]
    if pos == "split":
        tables["chia_tap.csv"] = [dict(file=r["file"],split=lot["chia_tap"][r["file"]])
                                   for r in matches if r["file"] in lot["chia_tap"]]
    return tables
