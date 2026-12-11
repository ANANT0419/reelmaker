"""Photo cache is keyed by the photo reference, not only the key (0033 `temple`, Dec 10).
Run: python -m unittest discover tests"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmaker import produce


class PhotoCache(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.img = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, meta):
        (self.img / f"{name}.jpg").write_bytes(b"old")
        (self.img / f"{name}.json").write_text(json.dumps(meta))

    def test_same_ref_reused(self):
        self.put("temple", {"title": "File:A.jpg", "ref": "File:A.jpg"})
        self.assertTrue(produce.cached_photo_ok(self.img, "temple", "File:A.jpg"))

    def test_new_ref_refetched(self):
        self.put("temple", {"title": "File:A.jpg", "ref": "File:A.jpg"})
        self.assertFalse(produce.cached_photo_ok(self.img, "temple", "File:B.jpg"))

    def test_old_sidecar_without_ref(self):
        self.put("temple", {"title": "File:Shri Jagannath Temple,Puri.jpg"})
        self.assertTrue(produce.cached_photo_ok(self.img, "temple", "File:Shri_Jagannath_Temple,Puri.jpg"))
        self.assertFalse(produce.cached_photo_ok(self.img, "temple", "File:Lord Jagannath temple at night.jpg"))

    def test_missing_sidecar_or_photo(self):
        (self.img / "x.jpg").write_bytes(b"old")
        self.assertFalse(produce.cached_photo_ok(self.img, "x", "File:A.jpg"))
        self.assertFalse(produce.cached_photo_ok(self.img, "y", "File:A.jpg"))

    def test_fetch_photos_refetches_changed_key(self):
        root = self.img
        img = root / "work" / "0099" / "img"
        img.mkdir(parents=True)
        (img / "temple.jpg").write_bytes(b"old")
        (img / "temple.json").write_text(json.dumps({"title": "File:A.jpg", "ref": "File:A.jpg"}))
        calls = []

        def fake_fetch(ref, dst):
            calls.append(ref)
            Path(dst).write_bytes(b"new")
            return {"title": ref, "author": "x", "license": "y"}

        with mock.patch.object(produce, "ROOT", root), mock.patch("reelmaker.photos.fetch", fake_fetch), \
                mock.patch.object(produce.time, "sleep", lambda s: None):
            produce.fetch_photos({"id": "0099", "photos": {"temple": "File:B.jpg"}})
            produce.fetch_photos({"id": "0099", "photos": {"temple": "File:B.jpg"}})
        self.assertEqual(calls, ["File:B.jpg"])
        self.assertEqual((img / "temple.jpg").read_bytes(), b"new")
        self.assertEqual(json.loads((img / "temple.json").read_text())["ref"], "File:B.jpg")


if __name__ == "__main__":
    unittest.main()
