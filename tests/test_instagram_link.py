"""Instagram gets a reel by public link first, and by bytes only if that fails (reelmaker/upload.py)."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmaker import instagram, posting, upload


class Reply:
    def __init__(self, body, code=200):
        self.body, self.status_code, self.text = body, code, str(body)

    def json(self):
        return self.body


class LinkFirst(unittest.TestCase):
    def run_upload(self, link_ok, **kw):
        self.containers, self.bytes_sent = [], 0

        def post(url, data=None, **_):
            if url.endswith("/media"):
                self.containers.append(data)
                return Reply({"id": str(len(self.containers))})
            if url.endswith("/media_publish"):
                return Reply({"id": "published-" + data["creation_id"]})
            self.bytes_sent += 1
            return Reply({})

        def get(url, **_):
            if url.endswith(("/me", "/7")):
                return Reply({"id": "7", "user_id": "7"})
            by_link = "video_url" in self.containers[int(url.rsplit("/", 1)[-1]) - 1]
            return Reply({"status_code": "FINISHED" if link_ok or not by_link else "ERROR"})

        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"IG_TOKEN": "t", "IG_USER_ID": "7"}), \
                mock.patch.object(upload.requests, "post", post), mock.patch.object(upload.requests, "get", get):
            v = Path(d) / "v.mp4"
            v.write_bytes(b"x")
            return upload.ig_upload(v, "caption", **kw)

    def test_link_is_enough(self):
        self.assertEqual(self.run_upload(True, cover_url="c", link="https://x/v.mp4"), "published-1")
        self.assertEqual(self.bytes_sent, 0)
        self.assertEqual(self.containers[0]["video_url"], "https://x/v.mp4")
        self.assertNotIn("upload_type", self.containers[0])

    def test_falls_back_to_bytes(self):
        self.assertEqual(self.run_upload(False, cover_url="c", link="https://x/v.mp4"), "published-3")
        self.assertEqual(self.bytes_sent, 1)
        self.assertEqual(self.containers[2]["upload_type"], "resumable")

    def test_without_link_as_before(self):
        self.assertEqual(self.run_upload(True), "published-1")
        self.assertEqual(self.bytes_sent, 1)


class NewestFirst(unittest.TestCase):
    def order(self, ids, listed):
        with mock.patch.object(posting, "config", lambda: {"instagram_order": listed}):
            return sorted(ids, key=instagram._rank)

    def test_newer_then_listed_then_older(self):
        self.assertEqual(self.order(["0073", "0101", "0110", "0103", "0080", "0109"], ["0101", "0103"]),
                         ["0110", "0109", "0101", "0103", "0080", "0073"])

    def test_no_list_is_newest_first(self):
        self.assertEqual(self.order(["0001", "0003", "0002"], None), ["0003", "0002", "0001"])


if __name__ == "__main__":
    unittest.main()
