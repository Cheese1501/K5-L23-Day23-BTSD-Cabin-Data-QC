import csv
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from PIL import Image
from streamlit.testing.v1 import AppTest
from review_store import REPORT_FIELDS, Reviews, dossier, high_oms, load_flags, progress


def link_dir(link, target):
    """Symlink a directory; on Windows without symlink privilege, use a junction instead."""
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        import _winapi
        _winapi.CreateJunction(str(target), str(link))


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "ket-qua").mkdir()
        (self.root / "mau").mkdir()
        shutil.copy(ROOT / "mau/issue_list.csv", self.root / "mau")
        self.path = self.root / "ket-qua/report_CAB-B01.csv"
        self.store = Reviews(self.root)
        self.rows = [dict(phan="oms",doi_tuong="1",vi_tri="ann=1",quy_tac="pose_dao_lr",
                          muc="cao",bai="Bài 4",chi_tiet="vai")]
        self.flags = self.write(self.rows)

    def write(self, rows):
        with self.path.open("w",newline="",encoding="utf-8") as file:
            writer = csv.DictWriter(file,REPORT_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return load_flags(self.path)

    def test_flag_identity_survives_reordering_and_disambiguates(self):
        rows = [*self.rows,dict(self.rows[0],chi_tiet="hông"),*self.rows]
        a = self.write(rows)
        b = self.write([rows[1],rows[0],rows[2]])
        self.assertEqual(len({f["key"] for f in a}),3)
        self.assertEqual([f["key"] for f in b],[a[i]["key"] for i in (1,0,2)])

    def test_decisions_drafts_export_and_restart(self):
        flag = self.flags[0]
        self.assertEqual(self.store.read(),{})
        with self.assertRaises(ValueError):
            self.store.export(self.flags)
        key = flag["key"]
        self.store.set(key,"decision","loi_that")
        self.assertEqual(self.store.status(self.store.read()[key]),"dang_kiem")
        for field in ("guideline","owner","action"):
            self.store.set(key,field,"test")
        self.store.attach(flag,Image.new("RGB",(8,8)))
        store = Reviews(self.root)
        review = store.read()[key]
        self.assertEqual(store.status(review),"loi_that")
        self.assertTrue((self.root / review["image"]).is_file())
        self.assertEqual(store.export(self.flags),1)
        with (self.root/"ket-qua/issue_list.csv").open(encoding="utf-8") as file, (self.root/"mau/issue_list.csv").open(encoding="utf-8-sig") as template:
            exported = csv.DictReader(file)
            self.assertEqual(exported.fieldnames,next(csv.reader(template)))
            self.assertEqual(next(exported)["anh_cat_hoac_toa_do"],review["image"])
            self.assertIsNone(next(exported,None))
        (self.root / review["image"]).unlink()
        self.assertEqual(store.status(review),"dang_kiem")
        store.set(key,"evidence","tọa độ")
        store.set(key,"decision","can_xem_them")
        self.assertEqual(store.status(store.read()[key]),"can_xem_them")
        self.assertEqual(store.export(self.flags),0)
        with (self.root/"ket-qua/issue_list.csv").open(encoding="utf-8") as file:
            self.assertEqual(list(csv.DictReader(file)),[])

    def test_completion_needs_both_conditions(self):
        flags = self.write(self.rows*2+[dict(self.rows[0],phan="dms",muc="tb")]*19)
        state = {f["key"]:"co_nham" for f in flags}
        state[flags[0]["key"]] = "can_xem_them"
        self.assertEqual(progress(flags,state),(20,1,2,False))
        state[flags[0]["key"]] = "loi_that"
        self.assertEqual(progress(flags,state),(21,2,2,True))
        for f in flags[-2:]:
            state[f["key"]] = "dang_kiem"
        self.assertEqual(progress(flags,state),(19,2,2,False))

    def test_dossier_joins_and_zero_cell(self):
        row = dict(file="x",person_id="p",source="real",light="day",consent_id="a")
        lot = dict(manifest=[row],nguoi={"p":{"phu_kien":"kinh"}},phieu={"a":{"consent_id":"a"}},
                   chia_tap={"x":"test"},muc_tieu={"muc_tieu_moi_o":2})
        for obj, pos, table in [("p","split","chia_tap.csv"),("x","consent_id","phieu_dong_y.csv"),
                                ("x","file","manifest.csv")]:
            self.assertTrue(dossier(lot,dict(doi_tuong=obj,vi_tri=pos))[table])
        tables = dossier(lot,dict(doi_tuong="ma_tran",vi_tri="kinh|night"))
        self.assertEqual(tables["muc_tieu.json"][0]["so_clip"],0)
        self.assertEqual(tables["manifest.csv"],[])

    def test_streamlit_review_and_export_in_temporary_workspace(self):
        # Real source media, disposable report/state/exports. Never write to the student's issue list.
        link_dir(self.root/"lo", ROOT/"lo")
        (self.root/"src").mkdir()
        app = self.root/"src/kiem_duyet.py"
        shutil.copy(ROOT/"src/kiem_duyet.py",app)
        flags = load_flags(ROOT/"ket-qua/report_CAB-B01.csv")
        def row(flag):
            return {k:flag[k] for k in REPORT_FIELDS}
        sample = [next(f for f in flags if f["phan"]=="hoso"),
                  next(f for f in flags if f["phan"]=="dms"), next(f for f in flags if high_oms(f))]
        self.write([row(f) for f in sample])
        ui = AppTest.from_file(str(app),default_timeout=60).run()
        self.assertFalse(ui.exception)
        self.assertEqual(ui.selectbox(key="active_flag").value,sample[2]["key"])
        self.assertFalse(ui.error)
        ui.button(key="attach-"+sample[2]["key"]).click().run()
        ui.text_area[0].set_value("Kiểm thử tự động trong thư mục tạm").run()
        for i in range(3):
            ui.text_input[i].set_value("fixture").run()
        ui.radio[0].set_value("co_nham").run()
        self.assertEqual(ui.metric[1].value,"1")
        next(b for b in ui.button if b.label=="Xuất issue_list.csv").click().run()
        self.assertTrue((self.root/"ket-qua/issue_list.csv").is_file())
        ui.selectbox(key="active_flag").select(sample[1]["key"]).run()
        self.assertFalse(ui.error)
        self.assertTrue(ui.get("video"))
        self.assertTrue(ui.select_slider)
        ui.selectbox(key="active_flag").select(sample[0]["key"]).run()
        self.assertFalse(ui.exception)
        self.assertTrue(any("manifest.csv" in m.value for m in ui.markdown))
        again = AppTest.from_file(str(app),default_timeout=60).run()
        self.assertEqual(again.metric[1].value,"1")
