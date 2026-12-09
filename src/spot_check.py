"""Deterministic CAB-B01 spot checks; all review decisions are entered by humans."""
import csv
import hashlib
import json
from io import BytesIO, StringIO
import random
import tempfile
from pathlib import Path

import streamlit as st
from review_store import dossier

SEED = 23
PEOPLE = ("Quyền", "Chi", "Bách", "Mạnh")
PENDING, CLEAN, MISSED, MORE = "Chưa kiểm", "Không phát hiện lỗi", "Phát hiện lỗi bỏ lọt", "Cần xem thêm"


def samples(lot, flags):
    rng = random.Random(SEED)
    blocked_images, blocked_clips, blocked_frames = set(), set(), set()
    files, persons, consents, cells = set(), set(), set(), set()
    images = {str(i["id"]): i["file_name"] for i in lot["coco"]["images"]}
    for f in flags:
        obj, pos = f["doi_tuong"], f["vi_tri"]
        if f["phan"] == "oms":
            blocked_images.add(obj)
            files.add(images[obj])
        elif f["phan"] == "dms":
            files.add(obj + ".mp4")
            if not pos:
                blocked_clips.add(obj)
            else:
                ends = list(map(int, pos.split("-")))
                blocked_frames.update((obj,n) for n in range(min(ends)-3,max(ends)+4))
        elif obj == "ma_tran":
            cells.add(pos)
        elif f["quy_tac"] == "ro_ri_nguoi":
            persons.add(obj)
        else:
            files.add(obj)
    # Exclude manifest records linked by a flagged file's participant or consent.
    for r in lot["manifest"]:
        if r["file"] in files:
            if r["person_id"]:
                persons.add(r["person_id"])
            if r["consent_id"]:
                consents.add(r["consent_id"])
    records = []
    for r in lot["manifest"]:
        accessory = lot["nguoi"].get(r["person_id"], {}).get("phu_kien","")
        if (r["file"] in files or r["person_id"] in persons or r["consent_id"] in consents
                or (r["source"] == "real" and accessory+"|"+r["light"] in cells)):
            continue
        records.append((r["file"],"file"))
    frames = [(clip,int(r["frame"])) for clip,rows in lot["frames"].items() if clip not in blocked_clips
              for r in rows if (clip,int(r["frame"])) not in blocked_frames]
    selection = []
    for module, pool, count in (("oms",[(k,"") for k in images.keys()-blocked_images],5),
                                ("dms",frames,10),("hoso",records,5)):
        for obj,pos in rng.sample(sorted(set(pool)),count):
            index = len(selection)
            selection.append(dict(ma_mau=f"SP-{index+1:02}",phan=module,doi_tuong=obj,vi_tri=str(pos),
                                  nguoi_kiem=PEOPLE[index%4],seed=SEED))
    return selection


def identity(row):
    return hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()[:20]


def atomic(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def audit_rows(root, selection):
    rows = []
    for sample in selection:
        path = root/"local/spot_check"/(identity(sample)+".json")
        state = dict(quyet_dinh=PENDING,loai_loi="",bang_chung="",guideline="",huong_xu_ly="",anh="")
        if path.exists():
            state.update(json.loads(path.read_text(encoding="utf-8")))
        rows.append(dict(sample,**state))
    return rows


def export(root, rows):
    buf = StringIO(newline="")
    writer = csv.DictWriter(buf,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    atomic(root/"ket-qua/spot_check.csv",buf.getvalue().encode())


def summary(rows):
    done_total = sum(r["quyet_dinh"] in (CLEAN, MISSED) for r in rows)
    misses = sum(r["quyet_dinh"] == MISSED for r in rows)
    lines = [f"Nhóm em đã kiểm {done_total}/{len(rows)} mẫu ngoài cờ, trong đó {misses} mẫu có lỗi bỏ lọt."]
    for part in ("oms","dms","hoso"):
        subset = [r for r in rows if r["phan"]==part]
        done = sum(r["quyet_dinh"] in (CLEAN,MISSED) for r in subset)
        missed = sum(r["quyet_dinh"]==MISSED for r in subset)
        rate = f"{100*missed/done:.1f}%" if done else "chưa có mẫu kết luận"
        lines.append(f"{part.upper()}: đã kiểm {done}/{len(subset)}, có lỗi bỏ lọt {missed} ({rate}).")
    return "\n".join(lines)


def audit_ui(root,lot,flags,oms,dms):
    selection = samples(lot,flags)
    rows = audit_rows(root,selection)
    st.subheader("Mẫu ngoài cờ")
    st.caption("Seed 23 · 5 ảnh OMS, 10 frame DMS, 5 hồ sơ. Tỷ lệ tính trên mẫu đã có kết luận của từng phần.")
    st.text_area("Tổng hợp để bổ sung mục 2",summary(rows),disabled=True)
    if st.button("Xuất spot_check.csv"):
        export(root,rows)
        st.success("Đã xuất ket-qua/spot_check.csv gồm cả trạng thái các mẫu đang chờ.")
    idx = st.selectbox("Mẫu kiểm tra", range(len(rows)),format_func=lambda i:
        " · ".join(str(rows[i][k]) for k in ("ma_mau","nguoi_kiem","phan","doi_tuong","vi_tri","quyet_dinh")))
    sample, row = selection[idx], rows[idx]
    key = identity(sample)
    flag = dict(sample,key=key)
    image = None
    if row["phan"]=="oms":
        image,_ = oms(lot,flag)
    elif row["phan"]=="dms":
        image,_ = dms(lot,flag,fixed=True)
    else:
        tables = dossier(lot,flag)
        for field in ("consent_id","split"):
            tables.update(dossier(lot,dict(flag,vi_tri=field)))
        for name,data in tables.items():
            st.write(name)
            st.dataframe(data,hide_index=True)
    with st.form("spot-"+key):
        options = [PENDING,CLEAN,MISSED,MORE]
        decision = st.radio("Kết luận mẫu",options,index=options.index(row["quyet_dinh"]))
        state = dict(quyet_dinh=decision,anh=row["anh"])
        for field,label in (("loai_loi","Loại lỗi"),("bang_chung","Bằng chứng / vị trí"),
                            ("guideline","Điều khoản guideline"),("huong_xu_ly","Hướng xử lý")):
            state[field] = st.text_input(label,row[field],key=key+field).strip()
        attach = image is not None and st.checkbox("Đính kèm ảnh đang xem")
        if row["anh"]:
            st.caption(row["anh"])
        if st.form_submit_button("Lưu mẫu"):
            if decision in (CLEAN,MISSED) and not (state["guideline"] and
                    (state["bang_chung"] or attach or state["anh"])):
                st.error("Cần bằng chứng và guideline để kết luận mẫu.")
                return
            if decision==MISSED and not (state["loai_loi"] and state["huong_xu_ly"]):
                st.error("Ghi loại lỗi và hướng xử lý cho lỗi bỏ lọt.")
                return
            if attach:
                buf = BytesIO()
                image.save(buf,format="PNG")
                data = buf.getvalue()
                path = Path("ket-qua/spot_check")/(sample["ma_mau"]+"-"+key+"-"+hashlib.sha256(data).hexdigest()[:10]+".png")
                atomic(root/path,data)
                state["anh"] = path.as_posix()
            atomic(root/"local/spot_check"/(key+".json"),json.dumps(state,ensure_ascii=False).encode())
            st.rerun()
