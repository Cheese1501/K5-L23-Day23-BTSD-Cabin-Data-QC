import csv
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from kiem_cabin import nap_lo
from review_store import load_flags
from spot_check import samples, audit_rows, summary, PENDING, MISSED, CLEAN
from streamlit.testing.v1 import AppTest
from test_review import link_dir


class SpotCheckTest(unittest.TestCase):
    def test_selection_and_summary(self):
        lot = nap_lo(ROOT/"lo/CAB-B01")
        flags = load_flags(ROOT/"ket-qua/report_CAB-B01.csv")
        rows = samples(lot,flags)
        self.assertEqual(rows,samples(lot,flags[::-1]))
        self.assertEqual(Counter(r["phan"] for r in rows), dict(oms=5,dms=10,hoso=5))
        self.assertEqual(set(Counter(r["nguoi_kiem"] for r in rows).values()),{5})
        self.assertEqual(len({(r["phan"],r["doi_tuong"],r["vi_tri"]) for r in rows}),20)
        for r in rows:
            for f in flags:
                if f["phan"]==r["phan"] and f["doi_tuong"]==r["doi_tuong"]:
                    self.assertEqual(f["phan"],"dms")
                    self.assertTrue(f["vi_tri"])
                    ends = list(map(int,f["vi_tri"].split("-")))
                    self.assertFalse(min(ends)-3 <= int(r["vi_tri"]) <= max(ends)+3)
            if r["phan"]=="hoso":
                rec = next(m for m in lot["manifest"] if m["file"]==r["doi_tuong"])
                for f in (x for x in flags if x["phan"]=="hoso"):
                    self.assertNotEqual(f["doi_tuong"],rec["person_id"])
                    for m in lot["manifest"]:
                        if m["file"]==f["doi_tuong"]:
                            self.assertNotEqual(m["person_id"],rec["person_id"])
                            if m["consent_id"]:
                                self.assertNotEqual(m["consent_id"],rec["consent_id"])
                    if f["doi_tuong"]=="ma_tran" and rec["source"]=="real":
                        self.assertNotEqual(f["vi_tri"],lot["nguoi"][rec["person_id"]]["phu_kien"]+"|"+rec["light"])
        with tempfile.TemporaryDirectory() as tmp:
            states = audit_rows(Path(tmp),rows)
        self.assertTrue(all(r["quyet_dinh"]==PENDING for r in states))
        states[0]["quyet_dinh"]=MISSED
        states[1]["quyet_dinh"]=CLEAN
        self.assertIn("50.0%",summary(states))

    def test_ui_export_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for sub in ("src","ket-qua"):
                (root/sub).mkdir()
            link_dir(root/"lo", ROOT/"lo")
            report = "ket-qua/report_CAB-B01.csv"
            shutil.copy(ROOT/report,root/report)
            app = root/"src/kiem_duyet.py"
            shutil.copy(ROOT/"src/kiem_duyet.py",app)
            ui = AppTest.from_file(str(app),default_timeout=60).run()
            self.assertIn("Kiểm tra ngoài cờ",[t.label for t in ui.tabs])
            ui.radio[-1].set_value(CLEAN)
            for widget in ui.text_input:
                if widget.label in ("Bằng chứng / vị trí","Điều khoản guideline"):
                    widget.set_value("test")
            next(w for w in ui.checkbox if w.label=="Đính kèm ảnh đang xem").check()
            next(b for b in ui.button if b.label=="Lưu mẫu").click().run()
            next(b for b in ui.button if b.label=="Xuất spot_check.csv").click().run()
            self.assertFalse(ui.exception)
            with (root/"ket-qua/spot_check.csv").open(encoding="utf-8") as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(sum(r["quyet_dinh"]==CLEAN for r in rows),1)
            self.assertTrue((root/rows[0]["anh"]).is_file())
            picker = next(w for w in ui.selectbox if w.label=="Mẫu kiểm tra")
            picker.select(5).run()
            self.assertFalse(ui.exception)
            self.assertTrue(ui.get("video"))
            next(w for w in ui.toggle if w.label=="Hiện landmark").set_value(False).run()
            self.assertFalse(ui.exception)
            next(w for w in ui.selectbox if w.label=="Mẫu kiểm tra").select(15).run()
            self.assertFalse(ui.exception)
            self.assertFalse((root/"ket-qua/issue_list.csv").exists())
            self.assertEqual((root/report).read_bytes(),(ROOT/report).read_bytes())
