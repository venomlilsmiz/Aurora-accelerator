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
    def test_orbit_header_backplate_suppressed_in_both_components(self):
        for file in ("glass/home.css","orbit/wheel.js"):
            css=(ROOT/file).read_text()
            for selector in ("#header.fWRX0yh9hj0-::before","#header.fWRX0yh9hj0-.gpfocuswithin::before"):
                self.assertIn(".BasicUI:has([data-aurora-true-orbit]) "+selector,css)
            self.assertRegex(css,r"#header\.fWRX0yh9hj0-\.gpfocuswithin::before\s*\{\s*content:none !important;\s*opacity:0 !important;")
        self.assertIn("VERSION = 6",(ROOT/"orbit/main.py").read_text())
        self.assertIn("version:6}",(ROOT/"orbit/wheel.js").read_text())
    def test_orbit_native_divider_hidden_without_layout_change(self):
        selector = '.BasicUI [data-aurora-true-orbit] .ReactVirtualized__Grid__innerScrollContainer > [role="listitem"] > .raCwrRi6010-:empty'
        for file in ("glass/home.css","orbit/wheel.js"):
            css=(ROOT/file).read_text()
            self.assertIn(selector + " {\n background:none !important;\n}", css)
        # The rule only changes paint, keeping virtualized list item geometry.
    def test_package_contents(self):
        for name,directory in [("Aurora-Orbit-1.1.0-alpha.3.zip","AuroraOrbit/"),("Aurora-Glass-1.1.0-alpha.3.zip","Aurora Glass/"),("Aurora-Accelerator-2.1.0-alpha.1.zip","Aurora Accelerator/")]:
            with zipfile.ZipFile(ROOT/"packages"/name) as z:
                self.assertIsNone(z.testzip())
                self.assertTrue(all(x.startswith(directory) for x in z.namelist()))
                self.assertTrue(all(".." not in Path(x).parts for x in z.namelist()))
        with zipfile.ZipFile(ROOT/"packages/Aurora-Suite-1.0.0-alpha.4.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertTrue(all(any(x.startswith(d) for x in z.namelist()) for d in ["AuroraOrbit/","Aurora Glass/","Aurora Accelerator/"]))
    def test_public_archives_exclude_private_controls_and_wrappers(self):
        forbidden=("fossilize-wrapper","adaptive_engine.py","accelerator.py","aurora-adaptive-train","commander","state.json","control.lock")
        for archive in (ROOT/"packages").glob("*.zip"):
            with zipfile.ZipFile(archive) as z:
                for name in z.namelist():
                    self.assertFalse(any(x in name.lower() for x in forbidden), name)
                    if name.endswith((".py",".js",".css",".json",".md",".sh")):
                        body=z.read(name).decode()
                        self.assertNotRegex(body,r"(?i)/home/ian|/var/home/ian|shaderToken|aurora-commander|desktop-commander|__auroraCommander")
                if "Accelerator" in archive.name or "Suite" in archive.name:
                    self.assertIn("Aurora Accelerator/worker_control.py",z.namelist())
    def test_archive_hashes(self):
        for line in (ROOT/"packages/SHA256SUMS.txt").read_text().splitlines():
            digest,name=line.split("  ")
            self.assertEqual(hashlib.sha256((ROOT/"packages"/name).read_bytes()).hexdigest(),digest)
if __name__=="__main__":unittest.main()
