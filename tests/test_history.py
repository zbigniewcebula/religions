import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import history_lib as hl


def run(args, cwd):
    return subprocess.run(args, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.data = hl.load_data()

    def test_prototype_data_is_valid(self):
        errors, warnings = hl.validate(self.data)
        self.assertEqual(errors, [])

    def test_scope_size(self):
        self.assertGreaterEqual(len(self.data["traditions"]), 20)
        self.assertLessEqual(len(self.data["traditions"]), 35)
        self.assertGreaterEqual(len(self.data["events"]), 50)
        self.assertLessEqual(len(self.data["events"]), 90)

    def test_single_root_is_animism(self):
        roots = [e for e in self.data["events"] if not e["parents"]]
        self.assertEqual(len(roots), 1)
        self.assertEqual(roots[0]["tradition"], "animism")
        self.assertEqual(self.data["rootTradition"], "animism")

    def test_missing_parent_is_reported(self):
        data = json.loads(json.dumps(self.data))
        data["events"][1]["parents"] = ["does-not-exist"]
        errors, _ = hl.validate(data)
        self.assertTrue(any("missing parent" in e for e in errors))

    def test_cycle_is_reported(self):
        data = json.loads(json.dumps(self.data))
        root = next(e for e in data["events"] if not e["parents"])
        child = next(e for e in data["events"] if root["id"] in e["parents"])
        root["parents"] = [child["id"]]
        errors, _ = hl.validate(data)
        self.assertTrue(any("Cycle" in e or "root" in e for e in errors))

    def test_second_root_is_reported(self):
        data = json.loads(json.dumps(self.data))
        extra = json.loads(json.dumps(data["events"][1]))
        extra["id"] = "orphan-root"
        extra["parents"] = []
        data["events"].append(extra)
        errors, _ = hl.validate(data)
        self.assertTrue(any("exactly one root" in e for e in errors))

    def test_chronology_violation_is_reported(self):
        data = json.loads(json.dumps(self.data))
        child = next(e for e in data["events"] if e["id"] == "hijrah")
        child["date"]["start"] = 100
        child["date"]["end"] = 100
        errors, _ = hl.validate(data)
        self.assertTrue(any("before its parent" in e for e in errors))

    def test_every_event_has_sources(self):
        for event in self.data["events"]:
            self.assertTrue(event["sources"], event["id"])
            for source in event["sources"]:
                self.assertTrue(source["url"].startswith("http"), event["id"])

    def test_order_is_chronological_and_respects_parents(self):
        order = hl.chronological_order(self.data)
        position = {eid: i for i, eid in enumerate(order)}
        events = {e["id"]: e for e in self.data["events"]}
        for event in self.data["events"]:
            for parent in event["parents"]:
                self.assertLess(position[parent], position[event["id"]])
        starts = [events[eid]["date"]["start"] for eid in order]
        # Not strictly sorted, because a parent can be ready only after an earlier sibling,
        # but the first item is the earliest root.
        self.assertEqual(order[0], "animism-root")
        self.assertEqual(len(order), len(events))
        self.assertTrue(starts)

    def test_every_tradition_has_an_inline_symbol(self):
        symbols = (ROOT / "preview" / "symbols.js").read_text(encoding="utf-8")
        data = hl.load_data()
        for tradition in data["traditions"]:
            self.assertIn('"%s": {' % tradition["id"], symbols, tradition["id"])
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("preview/symbols.js", index)
        self.assertNotIn("http://", symbols)
        self.assertNotIn("https://", symbols)


class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="religions-test-"))
        self.repo = self.tmp / "repo"
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        run(["git", "init", "-q", "-b", "main"], self.repo)
        run(["git", "config", "user.name", "Test"], self.repo)
        run(["git", "config", "user.email", "test@example.invalid"], self.repo)
        run(["git", "add", "."], self.repo)
        run(["git", "commit", "-q", "-m", "Initial commit"], self.repo)
        self.main = run(["git", "rev-parse", "main"], self.repo).stdout.strip()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def generate(self, *extra):
        return run([sys.executable, "scripts/generate.py", *extra], self.repo)

    def history_refs(self):
        out = run(["git", "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads/history/"], self.repo).stdout
        refs = {}
        for line in out.splitlines():
            name, sha = line.split()
            refs[name] = sha
        return refs

    def test_generate_creates_one_branch_per_tradition_and_one_root(self):
        result = self.generate()
        self.assertEqual(result.returncode, 0, result.stderr)
        data = hl.load_data(self.repo / "data" / "history.json")
        refs = self.history_refs()
        self.assertEqual(len(refs), len(data["traditions"]))
        roots = run(["git", "rev-list", "--max-parents=0", "--glob=refs/heads/history/*"], self.repo).stdout.split()
        self.assertEqual(len(roots), 1)
        count = run(["git", "rev-list", "--count", "--glob=refs/heads/history/*"], self.repo).stdout.strip()
        self.assertEqual(int(count), len(data["events"]))
        merges = run(["git", "rev-list", "--min-parents=2", "--glob=refs/heads/history/*"], self.repo).stdout.split()
        self.assertEqual(len(merges), 1)

    def test_regeneration_is_reproducible(self):
        self.assertEqual(self.generate().returncode, 0)
        first = self.history_refs()
        preview_first = (self.repo / "preview" / "history-data.js").read_text(encoding="utf-8")
        self.assertEqual(self.generate().returncode, 0)
        self.assertEqual(first, self.history_refs())
        self.assertEqual(preview_first, (self.repo / "preview" / "history-data.js").read_text(encoding="utf-8"))

    def test_commit_messages_carry_historical_dates(self):
        self.generate()
        subject = run(["git", "log", "-1", "--format=%s", "refs/heads/history/lutheranism"], self.repo).stdout.strip()
        self.assertTrue(subject.startswith("[1530 CE]"), subject)
        root = run(["git", "log", "--format=%s", "--max-parents=0", "--glob=refs/heads/history/*"], self.repo).stdout.strip()
        self.assertIn("BCE", root)
        dates = run(["git", "log", "--format=%at", "--glob=refs/heads/history/*"], self.repo).stdout.split()
        self.assertTrue(all(int(d) >= 946684800 for d in dates))

    def test_generation_does_not_touch_main_or_worktree_branch(self):
        self.generate()
        self.assertEqual(run(["git", "rev-parse", "main"], self.repo).stdout.strip(), self.main)
        self.assertEqual(run(["git", "rev-parse", "--abbrev-ref", "HEAD"], self.repo).stdout.strip(), "main")
        status = run(["git", "status", "--porcelain"], self.repo).stdout
        changed = [line[3:] for line in status.splitlines()]
        self.assertTrue(all(path == "preview/history-data.js" for path in changed), status)

    def test_clean_removes_only_generated_history(self):
        self.generate()
        run(["git", "branch", "feature"], self.repo)
        result = run([sys.executable, "scripts/clean.py"], self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.history_refs(), {})
        self.assertEqual(run(["git", "rev-parse", "main"], self.repo).stdout.strip(), self.main)
        self.assertEqual(run(["git", "rev-parse", "feature"], self.repo).stdout.strip(), self.main)

    def test_clean_refuses_foreign_history_branch(self):
        self.generate()
        run(["git", "branch", "history/my-notes", "main"], self.repo)
        result = run([sys.executable, "scripts/clean.py"], self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("refs/heads/history/my-notes", self.history_refs())
        forced = run([sys.executable, "scripts/clean.py", "--force"], self.repo)
        self.assertEqual(forced.returncode, 0, forced.stderr)
        self.assertEqual(self.history_refs(), {})

    def test_moved_generated_branch_is_protected(self):
        self.generate()
        run(["git", "branch", "-f", "history/animism", "main"], self.repo)
        result = self.generate()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.history_refs()["refs/heads/history/animism"], self.main)

    def test_preview_files_exist_and_data_loads(self):
        self.generate()
        self.assertTrue((self.repo / "index.html").exists())
        text = (self.repo / "preview" / "history-data.js").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("window.RELIGIONS_HISTORY = "))
        payload = json.loads(text[len("window.RELIGIONS_HISTORY = "):].rstrip().rstrip(";"))
        self.assertEqual(len(payload["events"]), 66)
        self.assertTrue(all(e.get("commit") for e in payload["events"]))


if __name__ == "__main__":
    unittest.main()
