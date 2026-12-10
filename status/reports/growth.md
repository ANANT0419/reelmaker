# Growth chat reports (newest first)

- 2026-12-10 04:55Z · Owner: old client secret deleted. Owner wants YouTube and Instagram handled separately. Plan in docs/15-growth.md §10: Instagram on its own slots (12:00/18:30/21:30 IST), YouTube first, then the next Instagram slot takes the waiting reel with the most YouTube views per hour after ~24 h; trial reels weekly. **NEEDS OWNER**: OK the plan, then the Instagram chat builds it in reelmaker/instagram.py.

- 2026-12-10 04:40Z · Owner moved the queued reels by hand; 0013 scheduled Dec 12 13:00 IST. Uploads log matches YouTube. The `upload unschedule` path can't clear a publishAt (YouTube keeps it), so rescheduling needs a direct new publishAt or Studio; worth a fix in reelmaker/upload.py (pipeline chat).
- 2026-12-10 04:30Z · Full-scope token in (owner): stats.yml OK, log says video stats: yes, analytics: yes. All 8 zero-view reels are public and went public on time; Analytics (Shown in feed) lands in ~2 days. Owner may now delete the old client secret.
- 2026-12-10 04:20Z · Owner decisions: 3 a day at 08:00/13:00/19:00 IST (config/pipeline.json); research back on, Indian temples only per docs/15-growth.md (docs/14 step 3 updated, tick targets 3 a day); keep the channel name, owner sets 8 old unrelated videos to Private.
- 2026-12-10 04:00Z · docs/15-growth.md on main ("Strategy: what to do now" first). Shorts don't crowd each other out; 8 public reels (0007/0009/0011/0018-0022) got 0-1 views, cause per video, not spacing. send_message to the lead was refused (untrusted device, no digest).
