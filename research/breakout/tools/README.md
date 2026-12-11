Scripts used for docs/20-breakout.md. They import `yt.py` and `chan.py` from `research/growth/tools/` (copy them alongside; `chan.py` needs the accessibility-text views parser in `disc3.py`). Public pages only; yt-dlp metadata works from the cloud until YouTube's bot check trips (~250 calls), then `history2.py` falls back to page scraping. No videos are downloaded.
- `disc3.py queries.txt out.jsonl`: Shorts from searches (any time + this month) with views and age.
- `resolve.py`: channel, subscribers and first-page median for the biggest hits.
- `history2.py @handle 60`: a channel's Shorts history (views, likes, date).
