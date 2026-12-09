"""In-memory positive and negative controls for the cabin rules (no lot or answer key)."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def point(x, y):
    return dict(x=str(x), y=str(y), outside="0", occluded="0", scope="")


def frame(n, **changes):
    return dict(dict(frame=str(n), eye="open", mouth="closed", gaze="road", head="front",
                     face_x1="0", face_x2="100", face_y1="0", face_y2="100"), **changes)


def face(eye_height=4, mouth_height=1):
    coords = {}
    for side, start in ((10, 14), (60, 22)):
        for j, (x, y) in enumerate([(0,0),(5,-1),(10,-1),(15,-1),(20,0),(15,1),(10,1),(5,1)]):
            coords[start+j] = (side+x, 35+y*eye_height)
    coords.update({42:(40,70), 46:(60,70), 44:(50,70-mouth_height), 48:(50,70+mouth_height)})
    pts = []
    for skeleton, ids in qc.SKELETON.items():
        fallback = {"longmaytrai":(20,20), "longmayphai":(70,20), "songmui":(45,50),
                    "moingoai":(45,70), "moitrong":(50,70)}
        for i in ids:
            p = point(*coords.get(i, fallback.get(skeleton, (0,0))))
            pts.append(dict(p, point_id=str(i), group="face", skeleton=skeleton))
    return pts


def dms(rows, points=None, events=()):
    return {"frames":{"clip":rows}, "events":{"clip":list(events)},
            "diem":{("clip", int(r["frame"])):pts for r,pts in zip(rows, points or [])}}


def event(kind, start, end):
    return dict(row="2", event=kind, start=str(start), end=str(end))


def person(belt="fastened"):
    return dict(id=8, category_id=1, bbox=[10,10,16,20],
                attributes=dict(belt=belt, age="adult", seat="A"))


def belt(i, poly):
    return dict(id=i, category_id=2, segmentation=[poly], attributes=dict(part="diagonal", seat="A"))


def oms(anns, pose=None):
    return dict(anh={4:anns}, ten_lop={1:"person", 2:"seatbelt", 3:"child_seat"},
                coco={"images":[dict(id=4,width=60,height=60)]}, pose={8:pose or {}},
                vung_ghe={"A":[0,0,30,60],"B":[31,0,59,60]})


class Rules(unittest.TestCase):
    def check(self, fn, lot):
        with patch.object(qc, "FLAGS", []):
            fn(lot)
            return [(r["quy_tac"],r["vi_tri"]) for r in qc.FLAGS]

    def test_consent(self):
        form = dict.fromkeys("muc_dich du_lieu thoi_han rut_lai lien_he don_vi".split(),"1")
        form.update(person_id="p", nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc")
        row = dict(file="a",source="real",consent_id="c",person_id="p")
        lot = dict(manifest=[row],nguoi={"p":{}},phieu={"c":form})
        for changes, expected in [({},[]), ({"consent_id":""},["thieu_phieu"]),
                ({"consent_id":"?"},["phieu_khong_ton_tai"]), ({"person_id":"q"},["phieu_sai_nguoi"]),
                ({"source":"synth","consent_id":""},[])]:
            lot["manifest"] = [dict(row, **changes)]
            self.assertEqual([r for r,_ in self.check(qc.todo1_hoso_phieu, lot)], expected)
        lot["manifest"] = [row]
        for field in form.keys()-{"person_id"}:
            lot["phieu"]["c"] = dict(form, **{field:"invalid"})
            self.assertEqual(self.check(qc.todo1_hoso_phieu, lot), [("phieu_khong_hop_le","consent_id")])

    def test_split_and_matrix(self):
        rows = [dict(file=k, source=s, person_id="p", light="day") for k,s in
                [("a","real"),("b","real"),("s","synth")]]
        lot = dict(manifest=rows,nguoi={"p":{"phu_kien":"kinh"}},chia_tap={"a":"train","b":"test","s":"test"},
                   muc_tieu=dict(hang=["kinh"],cot=["day","night"],muc_tieu_moi_o=1))
        fn = qc.todo2_hoso_chia_tap_ma_tran
        self.assertCountEqual(self.check(fn,lot), [("ro_ri_nguoi","split"),("synth_trong_test","split"),
                                                   ("o_thieu","kinh|night")])
        rows[1]["light"] = "night"
        lot["chia_tap"] = dict.fromkeys("abs","train")
        self.assertEqual(self.check(fn,lot), [])

    def test_frame_event_both_directions_and_overlap(self):
        rows = [frame(i, eye="closed") for i in range(16)]
        lot = dms(rows, events=[event("eyes_closed",0,15)])
        fn = qc.todo3_dms_su_kien_vs_frame
        self.assertEqual(self.check(fn,lot), [])
        rows[2].update(eye="open", head="?")
        lot["events"]["clip"].append(event("eyes_closed",15,30))
        self.assertCountEqual(self.check(fn,lot), [("su_kien_vs_frame","2-2"),("chong_lan","15-15"),
                                                  ("gia_tri_khong_hop_le","2-2")])
        for kind, field, value, minimum in [("eyes_closed","eye","closed",16),("yawn","mouth","yawn",30),
                                            ("phone","gaze","phone",30)]:
            rows = [frame(i, **{field:value}) for i in range(minimum)]
            self.assertEqual(self.check(fn,dms(rows)), [("frame_thieu_su_kien",f"0-{minimum-1}")])
            self.assertEqual(self.check(fn,dms(rows[:-1])), [])
            if kind != "eyes_closed":
                rows = [frame(i, **{field:value} if i<15 else {}) for i in range(30)]
                lot = dms(rows, events=[event(kind,0,29)])
                self.assertEqual(self.check(fn,lot), [])
                rows[14] = frame(14)
                self.assertEqual(self.check(fn,lot), [("su_kien_vs_frame","0-29")])

    def test_event_duration_inclusive(self):
        lot = dms([], events=[event("eyes_closed",10,25),event("eyes_closed",10,24),event("phone",60,31),
                              event("yawn",30,59),event("other",0,29)])
        self.assertCountEqual(self.check(qc.dms_bang_su_kien,lot), [("su_kien_qua_ngan","10-24"),
            ("end_nho_hon_start","31-60"),("gia_tri_khong_hop_le","0-29")])

    def test_ear_adapts_and_requires_consecutive_frames_per_eye(self):
        rows = [frame(i) for i in range(18)]
        pts = [face(1) for _ in rows]  # low open-eye baseline
        fn = qc.todo4_dms_ear
        self.assertEqual(self.check(fn,dms(rows,pts)), [])
        for i in range(5):
            pts[i][14:22] = face(0.2)[14:22]
        self.assertEqual(self.check(fn,dms(rows,pts)), [("ear_vs_nhan","0-4")])
        rows[2]["frame"] = "99"
        self.assertEqual(self.check(fn,dms(rows,pts)), [])

    def test_landmark_structure(self):
        pts = face()
        fn = qc.todo5_bai3_cau_truc
        self.assertEqual(self.check(fn,dms([frame(0)],[pts])), [])
        pts = [p for p in pts if p["skeleton"]!="songmui"]
        for p in pts:
            if p["skeleton"]=="mattrai":
                p["x"] = str(float(p["x"])+80)
        pts[0].update(occluded="1",outside="1")
        pts.append(pts[0])
        self.assertCountEqual([r for r,_ in self.check(fn,dms([frame(0)],[pts]))],
                              ["occ_va_out","trung_point_id","dao_trai_phai","thieu_skeleton"])

    def test_mask_uses_polygon_wrist_visibility_and_smaller_area(self):
        fn = qc.todo6_bai2_mat_na
        lot = oms([person()],{10:point(5,5)})
        self.assertEqual(self.check(fn,lot), [("thieu_mat_na","ann=8")])
        anns = lot["anh"][4]
        anns.append(belt(9,[0,0,25,0,0,25]))
        self.assertEqual(self.check(fn,lot), [("mat_na_phu_tay","ann=9;8")])
        lot["pose"][8][10]["occluded"]="1"
        self.assertEqual(self.check(fn,lot), [])
        lot["pose"][8][10] = point(24,24)  # inside bbox, outside triangle
        anns.append(belt(10,[1,1,4,1,4,4,1,4]))
        self.assertEqual(self.check(fn,lot), [("mat_na_trung","ann=9;10")])

    def test_pose_scope_occlusion_and_crossed_wrists(self):
        fn = qc.todo7_bai4_pose
        self.assertEqual(self.check(fn,oms([person()])), [("thieu_pose","ann=8")])
        pose = {i:point(20 if i%2==0 else 5,10) for i in range(1,18)}
        pose[10],pose[11] = pose[11],pose[10]
        lot = oms([person()],pose)
        self.assertEqual(self.check(fn,lot), [])
        pose[6],pose[7] = pose[7],pose[6]
        self.assertEqual(self.check(fn,lot), [("pose_dao_lr","ann=8")])
        for i in range(6,18):
            pose[i]["outside"]="1"
        pose[17]["occluded"]="1"
        self.assertCountEqual(self.check(fn,lot), [("pose_occ_out","ann=8"),("pose_thieu_scope","ann=8")])
        pose[1]["scope"]="UNCERTAIN_SCOPE"
        pose[17]["occluded"]="0"
        self.assertEqual(self.check(fn,lot), [])

    def test_identity_positive_and_negative(self):
        for file, note, expected in [
            ("Nguyen_Thu_Ha.mov","","danh_tinh_ten"),("nguyễn.thu.hà.mov","","danh_tinh_ten_nang_cao"),
            ("a","GPS 10.123,105.456","danh_tinh_gps"),("a","-10.123;105.456","danh_tinh_gps_nang_cao"),
            ("a","xe 51B-678.90","danh_tinh_bien_so"),("a","GPS tắt",None),("a","99.99,222.22",None)]:
            lot = dict(manifest=[dict(file=file,ghi_chu=note)])
            flags = self.check(qc.hoso_danh_tinh_co_ban,lot)+self.check(qc.tuychon_danh_tinh_nang_cao,lot)
            self.assertEqual([rule for rule,_ in flags], [expected] if expected else [])

    def test_mar_and_scenario(self):
        rows = [frame(i,mouth="talk") for i in range(10)]
        pts = [face(mouth_height=8) for _ in rows]
        lot = dms(rows,pts)
        lot.update(manifest=[dict(file="clip.mp4",scenario="test")],kich_ban={"test":{"su_kien_ky_vong":"yawn=1"}})
        fn = qc.tuychon_dms_mar_kich_ban
        self.assertCountEqual(self.check(fn,lot), [("mar_vs_nhan","0-9"),("lech_kich_ban","")])
        lot["events"]["clip"].append(event("yawn",0,29))
        rows[0]["mouth"]="yawn"
        self.assertEqual(self.check(fn,lot), [])
        rows[0]["mouth"]="talk"
        lot["diem"] = dms(rows,[face(mouth_height=2) for _ in rows])["diem"]
        self.assertEqual(self.check(fn,lot), [])

    def test_advanced_oms(self):
        p = person()
        chair = dict(id=9,category_id=3,bbox=[0,0,30,30],attributes={"seat":"A"})
        pose = {i:point(12,20) for i in (6,7,12,13)}
        pose[6]["occluded"]=pose[7]["occluded"]="1"
        p["attributes"]["age"]="child"
        fn = qc.tuychon_oms_nang_cao
        lot = oms([p,chair,belt(10,[0,0,10,0,0,10])],pose)
        self.assertEqual(self.check(fn,lot), [])
        lot["anh"][4].pop()
        p["attributes"]["seat"]="B"
        self.assertCountEqual([r for r,_ in self.check(fn,lot)], ["seat_theo_hong","belt_khong_can_cu","ghe_tre_lech"])
        lot["anh"][4].remove(p)
        self.assertEqual(self.check(fn,lot), [("ghe_tre_khong_tre","ann=9")])

    def test_face_geometry_and_jitter(self):
        rows = [frame(i) for i in range(2)]
        pts = [face(),face()]
        fn = qc.tuychon_bai3_vi_tri
        self.assertEqual(self.check(fn,dms(rows,pts)), [])
        for p in pts[1][14:30]:
            p["y"]="65"
        pts[1][10].update(x="101",occluded="1")
        self.assertCountEqual([r for r,_ in self.check(fn,dms(rows,pts))],["nhay_diem","thu_tu_doc","diem_ngoai_hop"])
        rows[1].update(head="up",frame="3")
        pts[1][10]["outside"]="1"
        self.assertEqual(self.check(fn,dms(rows,pts)), [])


if __name__ == "__main__":
    unittest.main()
