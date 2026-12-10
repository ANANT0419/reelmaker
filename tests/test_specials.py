"""Trend specials in the posting queue (docs/16-trends.md). Run: python -m unittest discover tests"""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from reelmaker import posting

UTC = timezone.utc


def ist(y, mo, d, h, m=0):
    return datetime(y, mo, d, h, m, tzinfo=posting.IST).astimezone(UTC)


class Specials(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.saved = {k: getattr(posting, k) for k in ("EPISODES", "SETTINGS", "PUBLISHED", "UPLOADS", "SLOTS_IST",
                                                         "SPECIAL_SLOTS_IST", "BUFFER_MAX", "PAUSED")}
        posting.EPISODES = root
        posting.SETTINGS = root / "settings"
        posting.PUBLISHED = root / "published.json"
        posting.UPLOADS = root / "uploads"
        posting.UPLOADS.mkdir()
        posting.SLOTS_IST = ["00:00", "06:00", "12:00", "18:00"]
        posting.SPECIAL_SLOTS_IST = posting.midpoints(posting.SLOTS_IST)
        posting.BUFFER_MAX = 2
        posting.PAUSED = False
        self.now = ist(2026, 12, 10, 10, 0)

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(posting, k, v)
        self.tmp.cleanup()

    def ep(self, eid, special=False, at=None):
        txt = f'id: "{eid}"\nslug: x\nstatus: ready\n' + ("special: true\n" if special else "")
        txt += f'special_at: "{at}"\n' if at else ""
        p = posting.EPISODES / f"{eid}-x.yaml"
        p.write_text(txt)
        return p

    def uploaded(self, eid, at, special=False):
        yt = {"id": "v" + eid, "at": 0, "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ")}
        if special:
            yt["special"] = True
        (posting.UPLOADS / f"{eid}.json").write_text(json.dumps({"youtube": yt}))
        done = json.loads(posting.PUBLISHED.read_text()) if posting.PUBLISHED.exists() else []
        posting.PUBLISHED.write_text(json.dumps(done + [eid]))

    def test_midpoints(self):
        self.assertEqual(posting.midpoints(["00:00", "06:00", "12:00", "18:00"]), ["03:00", "09:00", "15:00", "21:00"])
        self.assertEqual(posting.midpoints(["07:00", "19:00"]), ["01:00", "13:00"])

    def test_special_slot_is_a_midpoint(self):
        self.assertEqual(posting.next_special_slot(self.now), ist(2026, 12, 10, 15))

    def test_specials_go_in_order_one_per_slot(self):
        self.uploaded("0100", ist(2026, 12, 10, 15), special=True)
        self.uploaded("0101", ist(2026, 12, 10, 21), special=True)
        self.assertEqual(posting.next_special_slot(self.now), ist(2026, 12, 11, 3))

    def test_specials_dont_move_regular_queue(self):
        self.uploaded("0050", ist(2026, 12, 10, 12))
        before = posting.next_slot(self.now)
        self.uploaded("0100", ist(2026, 12, 11, 21), special=True)   # a special far ahead
        self.assertEqual(posting.next_slot(self.now), before)
        self.assertEqual(before, ist(2026, 12, 10, 18))

    def test_specials_dont_count_against_buffer(self):
        self.uploaded("0050", ist(2026, 12, 10, 12))
        self.uploaded("0100", ist(2026, 12, 10, 15), special=True)
        self.uploaded("0101", ist(2026, 12, 10, 21), special=True)
        self.assertEqual(posting.scheduled_ahead(self.now), 1)

    def test_full_buffer_still_lets_a_special_through(self):
        self.uploaded("0050", ist(2026, 12, 10, 12))
        self.uploaded("0051", ist(2026, 12, 10, 18))   # buffer of 2 is full
        self.ep("0060")
        self.assertIsNone(posting.next_due(self.now))
        sp = self.ep("0100", special=True)
        self.assertEqual(posting.next_due(self.now), sp)

    def test_due_special_goes_before_regular(self):
        self.ep("0060")
        sp = self.ep("0100", special=True)
        self.assertEqual(posting.next_due(self.now), sp)

    def test_pause_stops_specials_too(self):
        self.ep("0100", special=True)
        posting.PAUSED = True
        self.assertIsNone(posting.next_due(self.now))

    def test_held_special_waits(self):
        self.ep("0100", special=True)
        posting.SETTINGS.mkdir()
        (posting.SETTINGS / "0100.json").write_text('{"approved": false}')
        self.assertIsNone(posting.next_due(self.now))

    def test_explicit_special_at(self):
        p = self.ep("0100", special=True, at="2026-12-10T10:30:00Z")   # 16:00 IST
        self.assertEqual(posting.special_at(p), datetime(2026, 12, 10, 10, 30, tzinfo=UTC))
        self.assertEqual(posting.next_special_slot(self.now, posting.special_at(p)), datetime(2026, 12, 10, 10, 30, tzinfo=UTC))

    def test_special_at_with_comment(self):
        p = posting.EPISODES / "0101-x.yaml"
        p.write_text('id: "0101"\nstatus: ready\nspecial: true\nspecial_at: "2026-12-17T05:00:00Z"   # 10:30 IST\n')
        self.assertEqual(posting.special_at(p), datetime(2026, 12, 17, 5, 0, tzinfo=UTC))

    def test_explicit_special_at_near_regular_slot_falls_back(self):
        at = ist(2026, 12, 10, 18, 15)   # 15 min after a regular slot
        self.assertEqual(posting.next_special_slot(self.now, at), ist(2026, 12, 10, 15))

    def test_explicit_special_at_in_the_past_falls_back(self):
        self.assertEqual(posting.next_special_slot(self.now, ist(2026, 12, 10, 9)), ist(2026, 12, 10, 15))

    def test_explicit_time_already_taken_falls_back(self):
        self.uploaded("0100", ist(2026, 12, 10, 16), special=True)
        self.assertEqual(posting.next_special_slot(self.now, ist(2026, 12, 10, 16)), ist(2026, 12, 10, 15))

    def test_pinned_special_far_ahead_doesnt_push_others_back(self):
        self.uploaded("0100", ist(2026, 12, 17, 15), special=True)   # pinned with special_at
        self.assertEqual(posting.next_special_slot(self.now), ist(2026, 12, 10, 15))
        self.uploaded("0101", ist(2026, 12, 10, 15), special=True)
        self.assertEqual(posting.next_special_slot(self.now), ist(2026, 12, 10, 21))

    def test_instagram_follows_special_time(self):
        self.uploaded("0100", ist(2026, 12, 10, 15), special=True)
        self.assertEqual(posting.slot_time(posting.upload_log("0100")), ist(2026, 12, 10, 15))

    def test_claim_status_lines_are_not_special(self):
        p = posting.EPISODES / "0070-x.yaml"
        p.write_text('id: "0070"\nstatus: ready\nclaims:\n  - special: true\n')
        self.assertFalse(posting.is_special(p))


if __name__ == "__main__":
    unittest.main()
