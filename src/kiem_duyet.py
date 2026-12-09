"""Run with streamlit run src/kiem_duyet.py from the repository root."""
from collections import Counter
from pathlib import Path

import streamlit as st
from PIL import Image

from cabin_chuan import FPS, ear_mat, mar
from kiem_cabin import nap_lo, visible_face
from spot_check import audit_ui
from review_store import FINAL, STATUSES, Reviews, dossier, high_oms, load_flags, progress
from xem import doc_frame, render_dms, render_oms

ROOT = Path(__file__).resolve().parents[1]
LOT = ROOT / "lo/CAB-B01"
MODULES = {"dms":"DMS", "oms":"OMS", "hoso":"Hồ sơ"}
LEVELS = {"cao":"Cao", "tb":"Trung bình", "thap":"Thấp"}


@st.cache_resource(show_spinner="Đang mở dữ liệu CAB-B01…")
def load_lot(path):
    return nap_lo(path)


@st.cache_data(max_entries=12, show_spinner=False)
def annotated_frame(video, frame, _row, _points):
    return render_dms(doc_frame(video, frame), _row, _points)


def display_dms(lot, flag, fixed=False):
    clip = flag["doi_tuong"]
    rows = {int(r["frame"]): r for r in lot["frames"][clip]}
    indices = sorted(rows)
    if not indices:
        raise ValueError("Thiếu nhãn frame cho clip.")
    pos = flag["vi_tri"]
    start = int(pos.split("-")[0]) if pos else indices[0]
    default = min(indices, key=lambda n: abs(n-start))
    frame = default if fixed else st.select_slider("Frame kiểm tra", options=indices, value=default,
                             key=f"frame-{flag['key']}")
    video = LOT / "dms/video" / f"{clip}.mp4"
    st.video(str(video), start_time=frame // FPS)
    row, points = rows[frame], lot["diem"].get((clip, frame), [])
    overlay = not fixed or st.toggle("Hiện landmark", True, key="overlay-"+flag["key"])
    image = annotated_frame(str(video), frame, row, points) if overlay else doc_frame(video, frame)
    st.image(image, caption=f"{clip} · frame {frame}")
    groups = sorted({p["group"] for p in points})
    values = []
    for group in groups:
        coords = visible_face([p for p in points if p["group"] == group])
        values.append({"Nhóm":group, "EAR trái":ear_mat(coords, "mattrai"),
                       "EAR phải":ear_mat(coords, "matphai"), "MAR":mar(coords)})
    if values:
        st.dataframe(values, hide_index=True)
    with st.expander("Nhãn frame, sự kiện và điểm mặt"):
        st.write(row)
        st.dataframe(lot["events"].get(clip, []), hide_index=True)
        st.dataframe(points, hide_index=True)
        for r in lot["manifest"]:
            if Path(r["file"]).stem == clip and r["scenario"] in lot["kich_ban"]:
                st.write(lot["kich_ban"][r["scenario"]])
    return image, frame


def display_oms(lot, flag):
    img = int(flag["doi_tuong"])
    focus = {int(n) for n in flag["vi_tri"].removeprefix("ann=").split(";") if n}
    info = next(i for i in lot["coco"]["images"] if i["id"] == img)
    path = LOT / "oms/anh" / info["file_name"]
    anns = lot["anh"][img]
    pose = {a["id"]: list(lot["pose"][a["id"]].values()) for a in anns if a["id"] in lot["pose"]}
    overlay = st.toggle("Hiện nhãn trên ảnh", value=True, key="overlay-"+flag["key"])
    if overlay:
        image = render_oms(path, anns, lot["ten_lop"], pose, lot["vung_ghe"], focus)
        caption = "Khung xanh nhạt là vùng ghế."
        if focus:
            caption += " Viền trắng đánh dấu annotation của cờ."
    else:
        with Image.open(path) as source:
            image = source.convert("RGB")
        caption = "Ảnh gốc"
    st.image(image, caption=f"{info['file_name']} · {flag['vi_tri']} · {caption}")
    with st.expander("Annotation và điểm pose liên quan"):
        for a in anns:
            if not focus or a["id"] in focus:
                st.json(a)
                if a["id"] in pose:
                    st.dataframe(pose[a["id"]], hide_index=True)
    return image, None


def show_statistics(flags, statuses):
    with st.expander("Thống kê toàn lô"):
        cols = st.columns(3)
        for col, field, title, labels in zip(cols, ("phan","muc","status"),
                ("Module","Mức độ","Trạng thái"), (MODULES, LEVELS, STATUSES)):
            dist = Counter(statuses[f["key"]] if field == "status" else f[field] for f in flags)
            col.dataframe([{title:name, "Cờ":dist[k]} for k,name in labels.items()], hide_index=True)
        counts = Counter((MODULES[f["phan"]], f["quy_tac"]) for f in flags)
        st.dataframe([{"Module":part, "Quy tắc":rule, "Cờ":n}
                      for (part,rule),n in counts.most_common()], hide_index=True)


def review_editor(store, flag, saved, image, frame):
    key = flag["key"]

    def edit(field):
        store.set(key, field, st.session_state[f"{key}:{field}"])

    st.subheader("Phiếu kiểm")
    if image is not None and st.button("Đính kèm ảnh đang xem", key="attach-"+key):
        store.attach(flag, image, frame)
        st.rerun()
    if saved.get("image"):
        st.caption("Ảnh đã gắn · " + saved["image"])
        if st.button("Gỡ liên kết ảnh", key="detach-"+key):
            store.set(key, "image", "")
            st.rerun()
    for field, title in (("evidence", "Bằng chứng · tọa độ, quan sát hoặc bảng / khóa / cột"),
                         ("guideline", "Bài, phiên bản và điều khoản guideline"),
                         ("owner", "Người xử lý"), ("action", "Hành động đề xuất")):
        widget = st.text_area if field == "evidence" else st.text_input
        widget(title, value=saved.get(field,""), key=f"{key}:{field}", on_change=edit, args=(field,))
    decisions = ["chua_kiem", "can_xem_them", "loi_that", "co_nham"]
    decision = st.radio("Quyết định của người kiểm", decisions,
                        index=decisions.index(saved.get("decision","chua_kiem")),
                        format_func=STATUSES.get, key=f"{key}:decision", on_change=edit, args=("decision",))
    state = store.status(saved)
    if decision in FINAL and state not in FINAL:
        st.warning("Đã lưu nháp. Cần bằng chứng (ảnh hoặc văn bản), guideline, người xử lý và hành động để tính hoàn tất.")
    else:
        st.caption(f"Trạng thái · {STATUSES[state]}. Nội dung tự lưu khi rời ô nhập.")


def main():
    st.set_page_config(page_title="Kiểm duyệt cabin", layout="wide")
    st.title("Kiểm duyệt CAB-B01")
    flags = load_flags(ROOT / "ket-qua/report_CAB-B01.csv")
    review, audit = st.tabs(["Kiểm duyệt cờ", "Kiểm tra ngoài cờ"])
    with review:
        flagged_reviews(flags)
    with audit:
        audit_ui(ROOT, load_lot(str(LOT)), flags, display_oms, display_dms)


def flagged_reviews(flags):
    store = Reviews(ROOT)
    saved = store.read()
    statuses = {f["key"]:store.status(saved.get(f["key"], {})) for f in flags}
    done, priority_done, priority_total, ready = progress(flags, statuses)
    a, b, c = st.columns(3)
    a.metric("Cờ trong report", len(flags))
    b.metric("Đã xác nhận · tối thiểu 20", done)
    c.metric("OMS mức cao đã xác nhận", f"{priority_done} / {priority_total}")
    if ready:
        st.success("Đã đạt cả hai điều kiện kiểm duyệt.")
    show_statistics(flags, statuses)

    with st.sidebar:
        st.header("Hàng đợi")
        priority_only = st.checkbox("Chỉ OMS mức cao")
        module = st.selectbox("Module", [""]+list(MODULES), format_func=lambda k: MODULES.get(k,"Tất cả"))
        level = st.selectbox("Mức độ", [""]+list(LEVELS), format_func=lambda k: LEVELS.get(k,"Tất cả"))
        status = st.selectbox("Trạng thái", [""]+list(STATUSES), format_func=lambda k: STATUSES.get(k,"Tất cả"))
        rules = sorted({f["quy_tac"] for f in flags if not module or f["phan"] == module})
        rule = st.selectbox("Quy tắc", [""]+rules, format_func=lambda k: k or "Tất cả")
        st.divider()
        st.caption("Xuất các cờ đã xác nhận đủ thông tin trên toàn lô.")
        previous_export = (ROOT / "ket-qua/issue_list.csv").exists()
        if st.button("Xuất issue_list.csv", disabled=not (done or previous_export)):
            count = store.export(flags)
            st.success(f"Đã ghi {count} dòng vào ket-qua/issue_list.csv.")
    queue = [f for f in flags if (not priority_only or high_oms(f)) and (not module or f["phan"] == module)
             and (not level or f["muc"] == level) and (not rule or f["quy_tac"] == rule)
             and (not status or statuses[f["key"]] == status)]
    # Keep the open draft on screen if autosave changes its status mid-edit.
    filters = (priority_only, module, level, status, rule)
    active = st.session_state.get("active_flag")
    if status and st.session_state.get("last_filters") == filters:
        pinned = next((f for f in flags if f["key"] == active), None)
        if pinned and pinned not in queue:
            queue.append(pinned)
            st.caption("Cờ đang mở đã đổi trạng thái. Bạn có thể tiếp tục chỉnh sửa.")
    st.session_state.last_filters = filters
    queue.sort(key=lambda f: (not high_oms(f), f["muc"]!="cao", f["muc"]=="thap"))
    if not queue:
        st.info("Không có cờ khớp bộ lọc.")
        return
    lookup = {f["key"]:f for f in queue}
    def label(k):
        f = lookup[k]
        return f"{f['issue']} · {MODULES[f['phan']]} · {f['doi_tuong']} · {f['vi_tri'] or 'cấp clip'} · {f['quy_tac']}"
    key = st.selectbox(f"Chọn cờ ({len(queue)}) · ưu tiên OMS mức cao", list(lookup),
                       format_func=label, key="active_flag")
    flag = lookup[key]
    st.subheader(flag["quy_tac"])
    st.caption(f"{flag['bai']} · Mức {LEVELS[flag['muc']]} · {flag['doi_tuong']} · {flag['vi_tri'] or 'Cấp clip'}")
    st.write(flag["chi_tiet"])
    source, editor = st.columns([3,2])
    image, frame = None, None
    with source:
        lot = load_lot(str(LOT))
        try:
            if flag["phan"] == "oms":
                image, frame = display_oms(lot, flag)
            elif flag["phan"] == "dms":
                image, frame = display_dms(lot, flag)
            else:
                st.caption(f"Khóa / ô: {flag['doi_tuong']} · Cột / vị trí: {flag['vi_tri']}")
                for table, rows in dossier(lot, flag).items():
                    st.markdown(f"**{table}**")
                    if rows:
                        st.dataframe(rows, hide_index=True)
                    else:
                        st.caption("0 dòng khớp")
        except (ValueError, OSError, KeyError, StopIteration) as exc:
            st.error(f"Không mở được dữ liệu của cờ: {exc}")
    with editor:
        review_editor(store, flag, saved.get(key, {}), image, frame)


if __name__ == "__main__":
    main()
