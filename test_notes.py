import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import notes

TODAY = date(2030, 1, 1)


class NotesTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve() / "local"
        self.assertEqual(notes.read(self.root), {})
        self.a = notes.create(
            self.root, "one", "Reading", ["books"], "2030-01-02", "A first note", TODAY
        )
        self.b = notes.create(
            self.root, "two", "Follow up", [], "2030-01-01", "See [[one]]", TODAY
        )

    def test_formal_review_readback(self):
        repo = self.root.parent
        shelf = repo / "notes"
        def git(*args):
            subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        git("remote", "add", "origin", str(repo))
        notes.create(shelf, "active", "Current", [], None, "A", TODAY)
        notes.create(shelf, "past", "Due", [], "2020-01-01", "B", date(2020, 1, 1))
        trial = notes.create(shelf / "craft", "trial", "Trial", ["实验"], None, "状态：待验证", TODAY)
        (shelf / "ignored.txt").write_text("ignored")
        git("add", "notes")
        git("-c", "user.name=fixture", "-c", "user.email=test@local", "commit", "-qm", "notes")
        def report():
            return notes.review_report(repo, TODAY)
        data = report()
        self.assertEqual(data["format"], "brain.review")
        self.assertEqual((data["active"], data["due"], data["trials"]), (1, 1, 1))
        self.assertEqual((data["sync"], data["different"], data["recalled"]), ("matched", 0, 1))
        self.assertNotIn("Current", json.dumps(data))
        self.assertNotIn("Reading", json.dumps(data))
        script = repo / "notes.py"
        script.write_bytes(Path(notes.__file__).read_bytes())
        def cli(*args):
            return subprocess.run([sys.executable, "-I", script, *args], cwd=repo, capture_output=True, check=False)
        self.assertEqual(json.loads(cli("review-report").stdout)["recalled"], 1)
        self.assertNotEqual(cli("--root", "local", "review-report").returncode, 0)
        trial.write_text(trial.read_text().replace("待验证", "已验证"))
        (shelf / "past.md").unlink()
        notes.create(shelf, "new", "New", [], None, "C", TODAY)
        self.assertEqual(report()["different"], 3)
        self.assertEqual(report()["sync"], "different")
        git("remote", "remove", "origin")
        unavailable = report()
        self.assertEqual(unavailable["sync"], "unknown")
        self.assertIsNone(unavailable["different"])
        self.assertIsNone(unavailable["recalled"])

    def test_search(self):
        self.assertEqual(notes.query(self.root, "search", "BOOKS", TODAY), ["one"])
        self.assertEqual(notes.query(self.root, "search", "follow", TODAY), [])
        self.assertEqual(notes.query(self.root, "due", "", TODAY), ["two"])
        self.assertEqual(notes.query(self.root, "links", "one", TODAY), ["two"])
        self.assertEqual(notes.query(self.root, "audit", "", TODAY), [])
        self.b.write_text(self.b.read_text().replace("[[one]]", "[[lost]]"))
        self.assertEqual(notes.query(self.root, "audit", "", TODAY), ["two -> lost"])
        self.assertEqual(notes.query(self.root, "list", "", TODAY), ["one", "two"])
        with self.assertRaises(FileExistsError):
            notes.create(self.root, "one", "other", [], None, "x", TODAY)
        self.assertIn("first", self.a.read_text())

    def test_bad(self):
        for key, title, tags, due in [
            ("../x", "x", [], None),
            ("a", "", [], None),
            ("a", "x", [""], None),
            ("a", "x", [], "yesterday"),
            ("a", "x", [], "20200101"),
        ]:
            with self.assertRaises(ValueError):
                notes.create(self.root, key, title, tags, due, "x", TODAY)
        link = self.root / "alias.md"
        link.symlink_to(self.a)
        with self.assertRaises(ValueError):
            notes.read(self.root)
        link.unlink()
        self.a.write_text("bad")
        with self.assertRaises(ValueError):
            notes.read(self.root)
        with self.assertRaises(ValueError):
            notes.query(self.root, "search", "", TODAY)
        alternate = self.root.parent / "shadow"
        alternate.symlink_to(self.root)
        with self.assertRaises(ValueError):
            notes.read(alternate)

    def test_craft_unique_keys_and_in_place_review(self):
        nested = self.root / 'craft' / 'experience' / '2030'
        note = notes.create(nested, 'orchid', '兰花', ['观察'], None, 'See [[one]]', TODAY)
        (nested / 'index.json').write_text('{}')
        notes.create(self.root / 'other', 'stray', 'Other', [], None, 'not managed', TODAY)
        self.assertEqual(notes.query(self.root, 'search', '观察', TODAY), ['orchid'])
        self.assertEqual(notes.query(self.root, 'links', 'one', TODAY), ['orchid', 'two'])
        self.assertNotIn('stray', notes.read(self.root))
        self.assertEqual(notes.query(self.root, 'audit', '', TODAY), [])
        notes.review(self.root, 'orchid', '2031-01-01', TODAY)
        self.assertIn('2031-01-01', note.read_text(encoding='utf8'))
        self.assertFalse((self.root / 'orchid.md').exists())
        with self.assertRaises(FileExistsError):
            notes.create(self.root, 'orchid', 'Duplicate', [], None, 'old', TODAY)
        (self.root / 'orchid.md').write_bytes(note.read_bytes())
        with self.assertRaises(ValueError):
            notes.read(self.root)

    def test_craft_does_not_follow_directory_links(self):
        craft = self.root / 'craft'
        craft.mkdir()
        (craft / 'follow').symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            notes.read(self.root)

    def test_queue_rejects_draft_directory_links(self):
        def link_to_drafts(path):
            if sys.platform == "win32":
                import _winapi

                _winapi.CreateJunction(str(self.root), str(path))
            else:
                path.symlink_to(self.root, target_is_directory=True)

        shelf = self.root.parent / "notes"
        link_to_drafts(shelf)
        with self.assertRaises(ValueError):
            notes.review_queue(shelf, TODAY)
        with self.assertRaises(ValueError):
            notes.review_queue(shelf / "child", TODAY)
        if shelf.is_symlink():
            shelf.unlink()
        else:
            shelf.rmdir()
        shelf.mkdir()
        link_to_drafts(shelf / "craft")
        with self.assertRaises(ValueError):
            notes.review_queue(shelf, TODAY)

    def test_library_rejects_hardlinks_to_drafts(self):
        shelf = self.root.parent / 'notes'
        nested = shelf / 'craft' / 'experience'
        nested.mkdir(parents=True)
        original = self.a.read_bytes()
        for alias in (shelf / 'linked.md', nested / 'linked.md'):
            alias.hardlink_to(self.a)
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                notes.library(shelf, 'books', TODAY)
            with self.assertRaises(ValueError):
                notes.review_queue(shelf, TODAY)
            with self.assertRaises(ValueError):
                notes.review(shelf, 'linked', '2031-01-01', TODAY)
            self.assertEqual(self.a.read_bytes(), original)
            alias.unlink()
        self.assertEqual(notes.review_queue(shelf, TODAY), [])

    def test_queue_distinguishes_unreadable_and_empty(self):
        from unittest.mock import patch

        with patch.object(Path, "lstat", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                notes.review_queue(self.root, TODAY)

    def test_queue_due_first_without_duplicates(self):
        trial = "**状态　待验证。**\n\n比较两次结果。"
        nested = self.root / "craft" / "experience"
        notes.create(nested, "alpha", "实验", ["实验"], None, trial, TODAY)
        notes.create(self.root, "beta", "新试验", ["试验"], "2030-01-02", "状态：待验证", TODAY)
        notes.create(self.root, "zed", "旧试验", ["实验"], "2029-12-31", trial, date(2029, 1, 1))
        self.assertEqual(notes.review_queue(self.root, TODAY), [
            {"key": "zed", "reason": "due", "due": "2029-12-31"},
            {"key": "two", "reason": "due", "due": "2030-01-01"},
            {"key": "alpha", "reason": "trial", "due": None},
            {"key": "beta", "reason": "trial", "due": "2030-01-02"},
        ])
        self.assertEqual(notes.query(self.root, "due", "", TODAY), ["two", "zed"])
        self.assertEqual(notes.library(self.root, "实验", TODAY), [])
        self.assertEqual(notes.digest(self.root, TODAY)["trials"], 2)
        self.assertEqual(notes.query(self.root, "search", "旧试验", TODAY), [])
        self.assertEqual(notes.query(self.root, "search", "比较两次", TODAY), [])

    def test_trial_status_variants(self):
        for text in ["状态：待验证，稍后复查", "状态：`待验证`", "状态：**待验证**",
                     "- **状态**：待验证（补样本）", "  状态：待验证。", "状态：待验证."]:
            self.assertTrue(notes.pending_trial({"tags": ["实验"]}, text))

    def test_queue_skips_mentions_examples_and_done(self):
        for key, tags, body in [
            ("reading", ["阅读"], "状态：待验证"),
            ("mention", ["实验"], "上次的状态：待验证"),
            ("done", ["试验"], "状态：已验证。\n\n更改前：\n状态：待验证"),
            ("example", ["实验"], "```md\n**状态　待验证。**\n```\n`状态：待验证`"),
            ("similar", ["实验"], "状态：待验证据不足"),
        ]:
            notes.create(self.root, key, "待验证", tags, None, body, TODAY)
        self.assertEqual(notes.review_queue(self.root, date(2029, 12, 31)), [])

    def test_queue_cli_defaults_to_public_only(self):
        def queue(*options):
            return json.loads(subprocess.check_output(
                [sys.executable, "-X", "utf8", "-I", str(Path(notes.__file__).resolve()),
                 *options, "review-queue"], cwd=self.root.parent,
            ))

        self.a.write_text("invalid private draft", encoding="utf8")
        self.assertEqual(queue(), [])
        shelf = self.root.parent / "notes"
        path = notes.create(shelf, "entry", "Title", ["实验"], None, "**状态　待验证。**", TODAY)
        before = path.read_bytes()
        expected = [{"key": "entry", "reason": "trial", "due": None}]
        self.assertEqual(queue(), expected)
        self.assertEqual(queue("--root", "notes"), expected)
        self.assertEqual(queue("--root", "empty"), [])
        self.assertEqual(path.read_bytes(), before)

    def test_review(self):
        notes.review(self.root, "two", "2030-03-01", TODAY)
        self.assertEqual(notes.query(self.root, "search", "follow", TODAY), ["two"])
        self.assertIn("See [[one]]", self.b.read_text())
        with self.assertRaises(ValueError):
            notes.review(self.root, "two", "2030-01-01", TODAY)
        notes.create(self.root, "three", "Evergreen", [], None, "Notes", TODAY)
        self.assertEqual(notes.query(self.root, "search", "notes", TODAY), ["three"])
        with self.assertRaises(ValueError):
            notes.query(self.root, "other", "", TODAY)

    def test_parent(self):
        link = self.root.parent / "link"
        link.symlink_to(self.root)
        with self.assertRaises(ValueError):
            notes.create(link / "more", "x", "Title", [], None, "Private", TODAY)
        self.assertFalse((self.root / "more").exists())

    def test_concurrent(self):
        from unittest.mock import patch

        lock = self.root / ".review.lock"
        lock.mkdir()
        with self.assertRaises(FileExistsError):
            notes.review(self.root, "one", "2031-01-01", TODAY)
        lock.rmdir()
        original = notes.render

        def edit(meta, body):
            self.a.write_text(self.a.read_text() + " changed")
            return original(meta, body)

        with patch("notes.render", side_effect=edit), self.assertRaises(ValueError):
            notes.review(self.root, "one", "2031-01-01", TODAY)
        self.assertTrue(self.a.read_text().endswith(" changed"))
        self.assertFalse(lock.exists())

    def test_digest(self):
        result = notes.digest(self.root, TODAY)
        self.assertEqual(result, {"active": 1, "trials": 0, "due": 1, "new": 2, "unresolved": 0})
        self.assertNotIn("Reading", str(result))
        self.assertEqual(notes.digest(self.root, date(2030, 1, 8))["new"], 0)
        self.b.write_text(self.b.read_text() + "[[absent]]")
        self.assertEqual(notes.digest(self.root, TODAY)["unresolved"], 1)

    def test_library(self):
        self.assertIn("# Reading\n", self.a.read_text())
        self.b.write_text(self.b.read_text().replace("[[one]]", "[第一篇](one.md)"))
        self.assertEqual(notes.query(self.root, "links", "one", TODAY), ["two"])
        self.assertEqual(notes.digest(self.root, TODAY)["unresolved"], 0)
        self.assertEqual(
            notes.library(self.root, "book", TODAY), ["one · Reading · books"]
        )
        self.assertEqual(notes.library(self.root, "follow", TODAY), [])
        self.assertEqual(len(notes.library(self.root, "", TODAY)), 1)
        self.b.write_text(self.b.read_text().replace("one.md", "gone.md"))
        self.assertEqual(notes.query(self.root, "audit", "", TODAY), ["two -> gone"])
        self.assertEqual(notes.digest(self.root, TODAY)["unresolved"], 1)
        c = notes.create(
            self.root, "three", "Third", [], None, "# Third\n\nA note", TODAY
        )
        self.assertEqual(c.read_text().count("# Third"), 1)
        self.assertIn("three · Third", notes.library(self.root, "", TODAY))

    def test_source(self):
        for source in [" ", "a\nb"]:
            with self.assertRaises(ValueError):
                notes.create(self.root, "test", "Test", [], None, "Body", TODAY, source)
        path = notes.create(self.root, "test", "Test", [], None, "Body", TODAY, "Book")
        self.assertIn("**来源**  Book", path.read_text())

    def test_shelf(self):
        base = Path(__file__).resolve().parent
        shelf = base / "notes"
        home = (base / "README.md").read_text()
        self.assertTrue(notes.read(shelf))
        paths = notes.note_paths(shelf)
        for key, (meta, body) in notes.read(shelf).items():
            self.assertIn(f"({paths[key].relative_to(base).as_posix()})", home)
            self.assertIn("# " + meta["title"], body)
            if "这是待做的试验" in body:
                self.assertTrue(notes.pending_trial(meta, body), f"{key} must be marked as pending trial")
        self.assertEqual(notes.query(shelf, "audit", "", TODAY), [])
        # Pending trials must stay out of formal retrieval (library & search) and appear in review_queue.
        queue_keys = {item["key"] for item in notes.review_queue(shelf, date(2026, 12, 30))}
        self.assertIn("continuous-improvement", queue_keys)
        self.assertIn("format-trial", queue_keys)
        self.assertNotIn("continuous-improvement", notes.query(shelf, "search", "流程调整", date(2026, 12, 30)))
        self.assertEqual(
            [line for line in notes.library(shelf, "流程调整", date(2026, 12, 30)) if line.startswith("continuous-improvement ")],
            [],
        )

    def test_examples_are_not_links(self):
        body = r"""
`[sample](absent.md)` and \[escaped](none.md) and \[[hidden]]
```md
[[hidden]] [more](missing.md)
```
~~~
[another](missing.md)
~~~
[real](one.md) [[two]]
"""
        self.assertEqual(notes.references(body), {"one", "two"})
