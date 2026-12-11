import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"skills/specification-engineering/scripts"))
import speceng as s

class CorpusTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT/"examples/session", self.root, dirs_exist_ok=True)
        self.manifest = self.root/s.MANIFEST
        self.data = json.loads(self.manifest.read_text())

    def save(self):
        self.manifest.write_text(json.dumps(self.data))

    def types(self):
        return {x["type"] for x in s.validation(self.root)["findings"]}

    def ledger(self):
        records, defects, digests, revision = s.load_corpus(self.root)
        self.assertFalse(defects)
        return {"schema_version":"speceng.transform/v1","mode":"preview",
                "base_revision":revision,"mappings":[
                    {"source":key,"target":key,"source_digest":digests[a["path"]],
                     "class":"lossless-structural","disposition":"retained"}
                    for key,a in records.items() if s.active(a)]}

    def test_valid(self):
        self.assertEqual(self.types(), set())

    def test_duplicate_id(self):
        self.data["artifacts"].append(copy.deepcopy(self.data["artifacts"][0]))
        self.save()
        self.assertIn("duplicate-id",self.types())

    def test_duplicate_owner(self):
        self.data["artifacts"][1]["owner_key"] = self.data["artifacts"][0]["owner_key"]
        self.save()
        self.assertIn("duplicate-canonical-owner",self.types())

    def test_missing_owner(self):
        del self.data["artifacts"][0]["owner_key"]
        self.save()
        self.assertIn("missing-owner-key",self.types())

    def test_broken_reference(self):
        self.data["artifacts"][0]["links"][0]["target"] = "MISSING"
        self.save()
        self.assertIn("broken-reference",self.types())

    def test_missing_file(self):
        (self.root/"spec.md").unlink()
        self.assertIn("invalid-path",self.types())

    def test_path_traversal(self):
        self.data["artifacts"][0]["path"] = "../outside"
        self.save()
        self.assertIn("invalid-path",self.types())

    def test_symlink(self):
        (self.root/"alias.md").symlink_to(self.root/"spec.md")
        self.data["artifacts"][0]["path"] = "alias.md"
        self.save()
        self.assertIn("invalid-path",self.types())

    def test_supersession_cycle(self):
        self.data["artifacts"][3]["supersedes"] = ["REQ-REVOKE"]
        self.save()
        self.assertIn("supersession-cycle",self.types())

    def test_active_supersession(self):
        self.data["artifacts"][3].update(authority="normative",status="approved",owner_key="old")
        self.save()
        self.assertIn("active-supersession",self.types())

    def test_declared_conflict(self):
        self.data["artifacts"][0]["links"].append({"relation":"conflicts_with","target":"INV-AUTH"})
        self.save()
        self.assertIn("declared-active-conflict",self.types())

    def test_inactive_dependency(self):
        self.data["artifacts"][1]["status"] = "proposed"
        self.save()
        self.assertIn("inactive-dependency",self.types())

    def test_context_closure(self):
        package, defects = s.context(self.root,["REQ-REVOKE"])
        self.assertFalse(defects)
        self.assertEqual({r["id"] for r in package["requirements"]},{"REQ-REVOKE","INV-AUTH"})
        self.assertEqual([r["id"] for r in package["evidence"]],["TEST-REVOKE"])
        self.assertEqual(s.verify_context(self.root,package),(0,[]))

    def test_retired_root(self):
        package, defects = s.context(self.root,["REQ-OLD"])
        self.assertIsNone(package)
        self.assertTrue(defects)

    def test_stale_context_dirty_content(self):
        package,_ = s.context(self.root,["REQ-REVOKE"])
        (self.root/"spec.md").write_text("changed")
        self.assertEqual(s.verify_context(self.root,package)[0],4)

    def test_tampered_context(self):
        package,_ = s.context(self.root,["REQ-REVOKE"])
        package["requirements"].pop()
        self.assertEqual(s.verify_context(self.root,package)[0],1)

    def test_ledger_complete(self):
        self.assertEqual(s.check_ledger(self.root,self.ledger()),(0,[]))

    def test_ledger_unmapped(self):
        ledger = self.ledger()
        ledger["mappings"].pop()
        code, findings = s.check_ledger(self.root,ledger)
        self.assertEqual(code,1)
        self.assertIn("unmapped-normative-assertion",{f["type"] for f in findings})

    def test_ledger_review(self):
        ledger = self.ledger()
        ledger["mappings"][0].update(disposition="mapped",**{"class":"equivalent-rewrite"},semantic_claim="equivalent")
        self.assertEqual(s.check_ledger(self.root,ledger)[0],1)
        ledger["mappings"][0]["approval"] = {"status":"approved","decision_ref":"DEC-1"}
        self.assertEqual(s.check_ledger(self.root,ledger)[0],0)

    def test_protected_weakening(self):
        ledger = self.ledger()
        ledger["mappings"][0]["weakens_protected"] = True
        self.assertEqual(s.check_ledger(self.root,ledger)[0],1)

    def test_retirement_requires_approval(self):
        ledger = self.ledger()
        ledger["mappings"][0]["disposition"] = "retired"
        self.assertEqual(s.check_ledger(self.root,ledger)[0],1)

    def test_stale_ledger(self):
        ledger = self.ledger()
        (self.root/"spec.md").write_text("changed")
        self.assertEqual(s.check_ledger(self.root,ledger)[0],4)

    def test_bad_json(self):
        self.manifest.write_text('{"schema_version":"x","schema_version":"y"}')
        with self.assertRaises(s.InputError):
            s.load_corpus(self.root)

    def test_missing_manifest(self):
        self.manifest.unlink()
        with self.assertRaises(s.InputError):
            s.validation(self.root)

if __name__ == "__main__":
    unittest.main()
