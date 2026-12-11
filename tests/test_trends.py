"""Trend radar decisions, offline (docs/16-trends.md). Run: python -m unittest discover tests"""
import unittest
from datetime import date

from reelmaker import trends

CFG = {"niche_keywords": ["temple", "rama", "archaeolog*"], "exclude_keywords": ["mla", "riot*", "death*"],
       "topics": [{"id": "solstice", "name": "Solstice", "keywords": ["solstice", "newgrange"]}],
       "events": [{"id": "solstice", "date": "2026-12-21", "name": "Winter solstice", "peak_last_year": 72271},
                  {"id": "small", "date": "2026-12-15", "name": "Small day", "peak_last_year": 5000}]}


class Radar(unittest.TestCase):
    def test_keywords_are_whole_words(self):
        self.assertIsNone(trends.topic_of("Barack Obama", CFG))
        self.assertEqual(trends.topic_of("Newgrange lights up", CFG), "solstice")
        self.assertEqual(trends.topic_of("Archaeologists find temples", CFG), "niche:Archaeologists find temples")

    def test_excluded_never_a_topic(self):
        self.assertIsNone(trends.topic_of("MLA urges ban near temple", CFG))
        self.assertIsNone(trends.topic_of("Temple riots", CFG))
        self.assertEqual(trends.topic_of("Temple found", CFG), "niche:Temple found")

    def test_traffic(self):
        self.assertEqual(trends.traffic("200+"), 200)
        self.assertEqual(trends.traffic("50K+"), 50_000)
        self.assertEqual(trends.traffic("2,000+"), 2000)

    def test_calendar_plans_big_dates_3_to_14_days_ahead(self):
        cal = {s["topic"]: s["level"] for s in trends.calendar(CFG, date(2026, 12, 10))}
        self.assertEqual(cal, {"solstice": "planned", "small": "watch"})
        self.assertEqual(trends.calendar(CFG, date(2026, 12, 1))[0]["level"], "watch")   # 20 days out: too early

    def test_one_hot_source_is_not_enough(self):
        t = trends.decide([{"source": "wiki", "topic": "solstice", "level": "hot"}], CFG)
        self.assertEqual(t[0]["state"], "hot")

    def test_two_hot_sources_fire(self):
        t = trends.decide([{"source": "wiki", "topic": "solstice", "level": "hot"},
                           {"source": "gtrends", "topic": "solstice", "level": "hot"}], CFG)
        self.assertEqual(t[0]["state"], "fire")

    def test_extreme_fires_alone(self):
        t = trends.decide([{"source": "gtrends", "topic": "niche:x", "level": "extreme"}], CFG)
        self.assertEqual(t[0]["state"], "fire")

    def test_errors_and_quiet_are_ignored(self):
        self.assertEqual(trends.decide([{"source": "wiki", "topic": "solstice", "level": "quiet"},
                                        {"source": "wiki", "level": "error"}], CFG), [])


class OwnerTips(unittest.TestCase):
    def test_owner_tip_fires(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "requests.yaml"
            f.write_text("requests:\n  - {kind: trend, topic: 'temple reels with a slow zoom', link: 'https://instagram.com/reel/x'}\n"
                         "  - {kind: trend, topic: old, status: done}\n  - {kind: idea, topic: something}\n")
            saved, trends.REQUESTS = trends.REQUESTS, f
            try:
                tips = trends.owner_tips(CFG)
            finally:
                trends.REQUESTS = saved
        self.assertEqual(len(tips), 1)
        t = trends.decide(tips, CFG)
        self.assertEqual((t[0]["state"], t[0]["why"]), ("fire", "the owner reported it"))

    def test_instagram_without_token_is_a_source_error(self):
        import os
        from datetime import datetime, timezone
        saved = os.environ.pop("IG_TOKEN", None)
        try:
            out = trends.instagram({"instagram": {"hashtags": ["x"]}}, datetime.now(timezone.utc))
        finally:
            if saved is not None:
                os.environ["IG_TOKEN"] = saved
        self.assertEqual(out[0]["level"], "error")


if __name__ == "__main__":
    unittest.main()


def test_news_one_dead_feed_is_a_note_not_an_error(monkeypatch):
    from datetime import datetime, timezone
    from reelmaker import trends
    monkeypatch.setattr(trends, "get", lambda url, tries=4, ua=None: None if "pib" in url else b"<rss></rss>")
    out = trends.news(trends.load_input(), datetime(2026, 12, 11, tzinfo=timezone.utc))
    assert [s["level"] for s in out] == ["note"] and out[0]["feeds_failed"] == ["pib"]


def test_drug_bust_is_not_archaeology():
    from reelmaker import trends
    cfg = trends.load_input()
    assert trends.topic_of("NCB busts drug trafficking network; call centre unearthed", cfg) is None
    assert trends.topic_of("Kalaburagi to host Krishi Mela", cfg) is None
