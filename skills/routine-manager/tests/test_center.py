import copy, importlib.util, json, tempfile, unittest
from pathlib import Path
p=Path(__file__).resolve().parents[1]/"scripts/center.py"
spec=importlib.util.spec_from_file_location("center",p); c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
class CenterTests(unittest.TestCase):
 def setUp(self):
    self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)/"center"
    self.config={"name":"Studio","locale":"en","timezone":"UTC","areas":["Design"],"optional_modules":["learning","publications","knowledge"]}
    self.plan=c.make_plan(self.root,self.config)
 def tearDown(self):self.temp.cleanup()
 def init(self):return c.apply(self.root,self.plan,self.plan["approval_hash"])
 def add(self,r):
    d=c.read(self.root);return c.upsert(self.root,r,d["revision"])
 def test_plan_no_files(self):self.assertFalse(self.root.exists())
 def test_reject_unapproved_plan(self):
    with self.assertRaises(ValueError):c.apply(self.root,self.plan,"wrong")
    self.assertFalse(self.root.exists())
 def test_tampered_plan(self):
    bad=copy.deepcopy(self.plan);bad["config"]["areas"].append("Unapproved")
    with self.assertRaises(ValueError):c.apply(self.root,bad,self.plan["approval_hash"])
 def test_install_and_rerun(self):
    self.assertEqual(self.init()["result"],"created");self.assertEqual(c.read(self.root)["records"][0]["title"],"Design")
    self.assertEqual(self.init()["result"],"reused");self.assertEqual(len(c.read(self.root)["records"]),1)
    self.assertEqual(sorted(x.name for x in self.root.iterdir()),["center.json","index.html"])
 def test_nonempty_target(self):
    self.root.mkdir();(self.root/"personal.txt").write_text("untouched")
    with self.assertRaises(ValueError):self.init()
    self.assertEqual((self.root/"personal.txt").read_text(),"untouched")
 def test_different_config_does_not_overwrite(self):
    self.init();other=c.make_plan(self.root,dict(self.config,name="Other"))
    with self.assertRaises(ValueError):c.apply(self.root,other,other["approval_hash"])
    self.assertEqual(c.read(self.root)["name"],"Studio")
 def test_stale_write(self):
    self.init(); r={"id":"task-01","kind":"task","title":"Prepare draft","status":"pending","next":"Outline"}
    self.add(r)
    with self.assertRaises(ValueError):c.upsert(self.root,dict(r,status="active"),0)
    self.assertEqual(c.read(self.root)["records"][-1]["status"],"pending")
 def test_update_keeps_id_and_view(self):
    self.init();r={"id":"task-01","kind":"task","title":"Prepare draft","status":"active","next":"Outline"}
    self.add(r);self.add(dict(r,status="done-reported",evidence=["Owner reported completion"]))
    d=c.read(self.root);self.assertEqual(len(d["records"]),2);self.assertEqual(d["records"][-1]["id"],"task-01")
    self.assertFalse(c.audit(self.root)["issues"])
 def test_duplicate_title(self):
    self.init();r={"id":"task-01","kind":"task","title":"Prepare draft","status":"pending"}
    self.add(r)
    with self.assertRaises(ValueError):self.add(dict(r,id="task-02"))
 def test_idea_not_due(self):
    self.init()
    with self.assertRaises(ValueError):self.add({"id":"idea-01","kind":"idea","title":"A possible book","due":"2027-01-01"})
 def test_parent(self):
    self.init()
    with self.assertRaises(ValueError):self.add({"id":"project-01","kind":"project","title":"Draft","area_id":"area-99","outcome":"Review"})
 def test_verified_requires_evidence(self):
    self.init()
    with self.assertRaises(ValueError):self.add({"id":"task-01","kind":"task","title":"Draft","status":"done-verified"})
 def test_evidence_preservation(self):
    self.init();r={"id":"task-01","kind":"task","title":"Draft","status":"done-verified","evidence":["Test"]}
    self.add(r)
    with self.assertRaises(ValueError):self.add(dict(r,evidence=[]))
 def test_study_unknown(self):
    self.init();r={"id":"discipline-01","kind":"discipline","title":"Design tools","units":[{"id":"u1","title":"Layouts","studied":True,"autonomy":None,"evidence":["Read docs"]}]}
    self.add(r);self.assertIsNone(c.read(self.root)["records"][-1]["units"][0]["autonomy"])
    r["units"][0]["autonomy"]=80
    with self.assertRaises(ValueError):self.add(r)
 def test_unsafe_link_and_json_escape(self):
    self.init()
    with self.assertRaises(ValueError):self.add({"id":"capture-01","kind":"capture","title":"Unsafe","link":"javascript:alert(1)"})
    self.add({"id":"capture-02","kind":"capture","title":"</script><img src=x onerror=alert(1)>"})
    raw=(self.root/"index.html").read_text();self.assertNotIn("</script><img",raw)
 def test_schedule_needs_evidence(self):
    self.init()
    with self.assertRaises(ValueError):self.add({"id":"monitor-01","kind":"monitoring","title":"Review","status":"active"})
 def test_publication_requires_evidence(self):
    self.init()
    with self.assertRaises(ValueError):self.add({"id":"pub-01","kind":"publication","title":"A post","status":"published"})
 def test_knowledge_transfer_evidence(self):
    self.init()
    with self.assertRaises(ValueError):self.add({"id":"note-01","kind":"knowledge","title":"A note","status":"transferred"})
 def test_files_lazy_no_deletion(self):
    self.init();self.add({"id":"artifact-01","kind":"artifact","title":"A file","area_id":"area-01","link":"files/a.pdf"})
    self.assertIn("local-artifact-unavailable",[x["issue"] for x in c.audit(self.root)["issues"]]);self.assertFalse((self.root/"files").exists())
 def test_render_repair(self):
    self.init();(self.root/"index.html").write_text("stale");self.assertEqual(c.audit(self.root)["issues"],[{"issue":"view-out-of-sync"}]);c.write_view(self.root,c.read(self.root));self.assertEqual(c.audit(self.root)["issues"],[])
if __name__=="__main__":unittest.main()
