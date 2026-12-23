import ast, json, re, subprocess, unittest, zipfile, hashlib
from pathlib import Path
import package
ROOT=Path(__file__).resolve().parent
class SuiteTests(unittest.TestCase):
    def test_metadata_and_independence(self):
        theme=json.loads((ROOT/"glass/theme.json").read_text())
        for name in theme["inject"]:self.assertTrue((ROOT/"glass"/name).is_file())
        self.assertFalse(list((ROOT/"glass").glob("*.js")))
        backend=(ROOT/"orbit/main.py").read_text()
        self.assertIn('parent / "components"',backend)
        self.assertNotIn('themes" / "Aurora Glass"',backend)
        self.assertNotIn("create_subprocess_exec",backend)
        self.assertNotIn("shader_accelerator_enable",backend)
    def test_source_syntax_and_privacy(self):
        for p in list((ROOT/"orbit").rglob("*.js"))+list((ROOT/"orbit").rglob("*.py"))+list((ROOT/"glass").rglob("*.css")):
            s=p.read_text()
            self.assertNotRegex(s,r"(?i)commander|/home/ian|/var/home/ian|shaderToken|[a-f0-9]{40,}")
            if p.suffix==".js":subprocess.run(["node","--check",str(p)],check=True)
            if p.suffix==".py":ast.parse(s)
            if p.suffix==".css":self.assertEqual(s.count("{"),s.count("}"))
    def test_package_contents(self):
        for name,directory in [("Aurora-Orbit-1.1.0-alpha.1.zip","AuroraOrbit/"),("Aurora-Glass-1.1.0-alpha.1.zip","Aurora Glass/"),("Aurora-Accelerator-2.0.0-alpha.2.zip","Aurora Accelerator/")]:
            with zipfile.ZipFile(ROOT/"packages"/name) as z:
                self.assertIsNone(z.testzip())
                self.assertTrue(all(x.startswith(directory) for x in z.namelist()))
                self.assertTrue(all(".." not in Path(x).parts for x in z.namelist()))
        with zipfile.ZipFile(ROOT/"packages/Aurora-Suite-1.0.0-alpha.1.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertTrue(all(any(x.startswith(d) for x in z.namelist()) for d in ["AuroraOrbit/","Aurora Glass/","Aurora Accelerator/"]))
    def test_archive_hashes(self):
        for line in (ROOT/"packages/SHA256SUMS.txt").read_text().splitlines():
            digest,name=line.split("  ")
            self.assertEqual(hashlib.sha256((ROOT/"packages"/name).read_bytes()).hexdigest(),digest)
if __name__=="__main__":unittest.main()
