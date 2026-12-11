from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import package

class PackageTests(unittest.TestCase):
    def test_distributions(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            package.build(out)
            paths = sorted(out.glob("*.zip"))
            self.assertEqual(len(paths),4)
            digests = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
            package.build(out)
            self.assertEqual(digests,{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
            for p in paths:
                with zipfile.ZipFile(p) as z:
                    self.assertIsNone(z.testzip())
                    self.assertFalse(any("__pycache__" in n for n in z.namelist()))
                    if "-plugin-" in p.name and "-claude-" not in p.name:
                        self.assertEqual(json.loads(z.read("plugin.json"))["name"],"speccanon")
                        self.assertEqual(z.read("skills/specification-engineering/SKILL.md"),(package.SKILL/"SKILL.md").read_bytes())
                    if "-skill-" in p.name:
                        self.assertEqual(z.read("specification-engineering/SKILL.md"),(package.SKILL/"SKILL.md").read_bytes())
                    if "-chat-" in p.name:
                        self.assertIn(b"Non-negotiable rules",z.read("BOOTSTRAP.md"))
                        self.assertIn("references/selection.md",z.namelist())

if __name__ == "__main__":
    unittest.main()
