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

    def test_craft_subfolders_have_unique_keys_and_review_in_place(self):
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
        self.assertEqual(result, {"active": 1, "due": 1, "new": 2, "unresolved": 0})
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
        self.assertEqual(notes.query(shelf, "audit", "", TODAY), [])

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
