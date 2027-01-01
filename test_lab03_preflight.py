# ALINA LAB-03 — L03-R01-PREFLIGHT: synthetic tests of local Git identity.
# No genuine project artifacts, external network, models or dependencies.
import argparse
import hashlib
import json
import zipfile
import importlib.util
import pathlib
import subprocess
import tempfile
import unittest

P = pathlib.Path(__file__).resolve().parent / "RUN_LAB_03_PREFLIGHT.py"
spec = importlib.util.spec_from_file_location("lab03_preflight", P)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = pathlib.Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic")
        self.git("config", "user.email", "synthetic@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.autocrlf", "false")
        data = b"synthetic test\n"
        (self.repo / "fixture.py").write_bytes(data)
        self.git("add", "fixture.py")
        self.git("commit", "-qm", "synthetic")
        self.pin = {"commit": self.git("rev-parse", "HEAD"),
                    "path": "fixture.py", "blob": self.git("rev-parse", "HEAD:fixture.py"),
                    "sha256": hashlib.sha256(data).hexdigest()}

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args]).decode().strip()

    def test_exact_pin(self):
        self.assertEqual(mod.probe(self.repo, self.pin), "VERIFIED_PIN")

    def test_working_tree_change_does_not_change_historical_pin(self):
        (self.repo / "fixture.py").write_text("changed")
        self.assertEqual(mod.probe(self.repo, self.pin), "VERIFIED_PIN")

    def test_wrong_blob(self):
        self.assertEqual(mod.probe(self.repo, dict(self.pin, blob="0"*40)), "BLOB_MISMATCH")

    def test_wrong_sha256(self):
        self.assertEqual(mod.probe(self.repo, dict(self.pin, sha256="0"*64)), "SHA256_MISMATCH")

    def test_missing_commit(self):
        self.assertEqual(mod.probe(self.repo, dict(self.pin, commit="0"*40)), "PIN_NOT_AVAILABLE_LOCALLY")

    def test_report_and_zip(self):
        old_here, old_pins = mod.HERE, mod.PINS
        self.addCleanup(setattr, mod, "HERE", old_here)
        self.addCleanup(setattr, mod, "PINS", old_pins)
        mod.HERE = self.repo
        mod.PINS = [dict(self.pin, id="SYNTHETIC", repo="alina-knowledge-worker")]
        self.git("branch", "-m", mod.BRANCH)
        with tempfile.TemporaryDirectory() as output:
            args = argparse.Namespace(scan_root=[], repo=[], evidence_root=pathlib.Path(output))
            self.assertEqual(mod.run(args), 0)
            report = next(pathlib.Path(output).glob("*/REPORT.json"))
            payload = report.read_bytes()
            self.assertEqual(json.loads(payload)["verified"], 1)
            with zipfile.ZipFile(report.parent / "REPORT_BUNDLE.zip") as bundle:
                self.assertEqual(bundle.read("REPORT.json"), payload)
                self.assertEqual(bundle.read("SHA256SUMS.txt").decode().split()[0],
                                 hashlib.sha256(payload).hexdigest())
            mod.PINS = [dict(mod.PINS[0], sha256="0"*64)]
            self.assertEqual(mod.run(args), 2)

    def test_missing_repo(self):
        self.assertEqual(mod.probe(self.repo / "absent", self.pin), "NOT_A_LOCAL_GIT_WORKTREE")

if __name__ == "__main__":
    unittest.main()
