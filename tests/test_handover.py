"""The trip of a finished video through the private repo. Run: python -m unittest discover tests"""
import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from reelmaker import handover, master


def git(d, *a):
    return subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


class Handover(unittest.TestCase):
    BRANCH = "claude/chat"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.origin, self.chat, self.runner = (self.root / n for n in ("origin.git", "chat", "runner"))
        git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        git(self.origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        git(self.root, "clone", "-q", str(self.origin), str(self.chat))
        (self.chat / "README.md").write_text("private\n")
        git(self.chat, "add", "."), git(self.chat, "commit", "-qm", "first"), git(self.chat, "push", "-q", "origin", "HEAD:main")
        git(self.root, "clone", "-q", "--depth=1", self.origin.as_uri(), str(self.runner))
        self.ep = self.root / "0999-test.yaml"
        self.ep.write_text('id: "0999"\nslug: test\nstatus: draft\nreel3d: reels3d/test\n')
        self.video, self.out = self.root / "v.mp4", self.root / "out" / "upload.mp4"
        self.video.write_bytes(os.urandom(2500))
        for p in (mock.patch.object(handover, "PART", 1000), mock.patch.object(master, "_paths", lambda e: ("master-0999", self.out)),
                  mock.patch.object(handover.cleanup, "posted", lambda: []),
                  mock.patch.dict(os.environ, {f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER")
                                               for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))})):
            p.start()
            self.addCleanup(p.stop)

    def push(self):
        c = handover.pack(self.chat, self.BRANCH, self.ep, self.video)
        git(self.chat, "push", "-q", "origin", f"{c}:refs/heads/{self.BRANCH}")
        return c

    def receive(self, commit, put=True, check=False):
        with mock.patch.object(master, "put", return_value=put) as p, contextlib.redirect_stdout(io.StringIO()):
            try:
                handover.receive(self.ep, commit, self.runner, check)
            finally:
                self.put_calls = p.call_count

    def tip(self):
        return git(self.origin, "rev-parse", f"refs/heads/{self.BRANCH}")

    def test_same_file_arrives_and_the_branch_is_put_back(self):
        git(self.chat, "checkout", "-qb", self.BRANCH)
        (self.chat / "draft.txt").write_text("my draft\n")
        git(self.chat, "add", "."), git(self.chat, "commit", "-qm", "draft"), git(self.chat, "push", "-q", "origin", self.BRANCH)
        before = self.tip()
        self.receive(self.push())
        self.assertEqual(self.out.read_bytes(), self.video.read_bytes())
        self.assertEqual((self.put_calls, self.tip()), (1, before))

    def test_status_may_change_but_not_the_reel(self):
        c = self.push()
        self.ep.write_text(self.ep.read_text().replace("draft", "ready"))
        self.receive(c, check=True)
        c = self.push()
        self.ep.write_text(self.ep.read_text().replace("reels3d/test", "reels3d/other"))
        with self.assertRaises(SystemExit):
            self.receive(c)
        self.assertEqual(self.put_calls, 0)

    def test_check_makes_no_release(self):
        self.receive(self.push(), check=True)
        self.assertEqual(self.put_calls, 0)

    def test_failed_release_keeps_the_private_copy(self):
        c = self.push()
        with self.assertRaises(SystemExit):
            self.receive(c, put=False)
        self.assertEqual(self.tip(), c)

    def test_posted_reel_is_refused(self):
        c = self.push()
        with mock.patch.object(handover.cleanup, "posted", lambda: ["0999"]), self.assertRaises(SystemExit):
            self.receive(c)
        self.assertEqual(self.put_calls, 0)

    def test_later_work_on_the_branch_is_never_dropped(self):
        c = self.push()
        git(self.chat, "checkout", "-q", "--detach", c), git(self.chat, "commit", "-q", "--allow-empty", "-m", "later")
        git(self.chat, "push", "-q", "origin", f"HEAD:refs/heads/{self.BRANCH}")
        later = self.tip()
        self.receive(c)
        self.assertEqual(self.tip(), later)

    def test_second_send_waits_for_the_first(self):
        self.push()
        with self.assertRaises(SystemExit):
            self.push()


if __name__ == "__main__":
    unittest.main()
