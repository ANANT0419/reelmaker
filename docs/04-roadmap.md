# Roadmap

## Phase 0: foundation (done in this session)
- [x] Study the reference short → `01-reference-study.md`
- [x] Content rules → `02-content-bible.md`
- [x] Free tool stack research → `03-tools-and-free-options.md`
- [x] Offline renderer: Commons photos + Kokoro voice + Ken Burns + word captions + title card
- [x] Demo episode 0001 (Kailasa, Ellora), with a claim ledger and an auto-generated description, sources and credits

## Phase 1: manual publishing (you upload)
- [ ] You review the demo: voice, caption style, pace, title card. Tune the defaults.
- [ ] Decide: English, Hindi or both (Kokoro has Hindi voices); channel name and handle
- [ ] Build a 30-topic backlog (`topics/backlog.yaml`), researched by Claude in batches
- [ ] Add AI-illustration support (scene `image: {prompt: ...}`) for the unphotographable, labelled in the description
- [ ] Royalty-free music folder plus automatic ducking (already supported via `--music`)
- [ ] First 10–20 uploads by hand; watch retention (the first-3-second drop-off especially)

## Phase 2: automation
- [ ] Push to GitHub; GitHub Actions workflow renders episodes in `episodes/ready/`
- [ ] `upload_youtube.py` (Data API v3, OAuth refresh token as a repo secret); apply for the API audit so uploads aren't stuck private
- [ ] `upload_instagram.py` (Graph API Reels, Business account); host the mp4 at a public URL (GitHub Release asset or similar) for `video_url`
- [ ] Scheduled Claude task: every Sunday, research and write next week's 7–14 episode files → opens a PR you approve (your quality gate)
- [ ] Posting schedule: 1–3/day at your audience's peak hours

## Phase 3: scale (only once quality holds)
- [ ] Hindi versions of winning episodes (same visuals, new voice and captions)
- [ ] Optional GPU step for AI hero shots (Wan 2.2 / LTX-2.3)
- [ ] Analytics loop: pull views and retention via APIs, feed the winning formats back into topic selection
