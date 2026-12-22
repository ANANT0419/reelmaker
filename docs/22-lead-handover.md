# Lead handover (read this first as a new lead chat)

Written 11 Dec 2026 ~11:45Z by lead #1 (session_01JivD5232a2FZqUmyd8fBtv), which grew too long.

## How to start a new lead chat (owner)
Open a new Claude Code chat on the reelmaker repo and paste:
"continue reelmaker as lead: read docs/22-lead-handover.md, docs/13-chats.md and docs/10-status.md".
A lead created by the old lead first announces its own session id to every chat (send_message) and
updates the Lead line in docs/13-chats.md, so reports reach it.

## Chat-length rule (owner, Dec 11)
When any chat gets long (many hours of work, or replies that re-read a huge history), it writes a
handover note (what it owns, state, open items, ids) into its docs/mailbox, starts or asks for a fresh
chat, and stops. Long chats cost far more per message on the Pro plan and lose detail.

## The owner
- Wants: original, fact-checked temple/religion/"connecting the dots" Shorts + Reels, 24/7, quality first.
- Plan: Claude **Pro** (not Max). Balance quality and limit: Opus where viewers see it, Sonnet/GitHub for routine.
- Style: short, plain updates; simple words; ask before big changes; tell them proactively
  (they asked "why am I not updated?" once: never let them discover a failure first).
- Rule: the lead routes every task to its module chat (or starts one); the lead never does module work.
- Never: print/commit credentials; ask for tokens in chat; retry safety-blocked actions; commit third-party videos.

## Where to look each turn
- `status/reports/*.md` (mailbox; newest line first; "**NEEDS OWNER**" lines), `status/tick.json`,
  `status/watchdog.json`, `status/audit.json` (when the auditor lands), docs/10-status.md "Now".
- Chats can't always send_message the lead (untrusted device); the mailbox is the reliable channel.

## Current state (Dec 11, 11:45Z)
- Posting: YouTube 08:00/13:00/19:00 IST (YouTube publishAt), ~18 scheduled ahead (cap 20).
  Instagram @aporia3.14 at 12:00/18:30/21:30 IST, 24 h after YouTube; posted 0023, 0041, 0040.
  Meta's account check blocked the API Dec 10 15:23Z → Dec 11 02:58Z (cleared by the owner).
- On time: clock.yml self-renewing loop + the owner's cron-job.org ping every 5 min + tick --ensure-loop.
  Phone alerts: ntfy topic in config/pipeline.json (owner to confirm they subscribed).
- Specials: Ramayana 0038-0041 (Dec 10-11), Vaikuntha 0042-0045 (Dec 17-18), solstice 0046-0049 (Dec 19-20).
  Christmas: owner said **not now**; trend chat asks again Dec 17 (last start Dec 18).
- Builds on the Mac (`builder: mac`); GitHub cloud tested and ready behind the dashboard switch.
- Covers: first frame = poster, YouTube thumbnails set by covers-set.yml, Instagram cover_url (thumbnails chat).
- Editing: "a visual for every sentence" is the default (docs/19 THE RULE); batch 7 is the first batch under it,
  held at `editing review` for the editing chat before it builds.
- Research: all research/scripts now by the Research & scripts chat (Opus, high effort); batch 7 in progress.
- Dashboard v2026.12.11-3: minimal, collapsible sections, Next on YouTube / Next on Instagram;
  System health section planned (auditor + dashboard chats agreed a data contract in docs/08).

## Open items / waiting on
- Breakout study (docs/20) → relay top findings to the owner.
- Auditor first run + System health section → tell the owner; cleanups only after owner approval.
- Thumbnails chat re-checks traffic sources ~Dec 13 (Analytics lag) → relay.
- 0-view reels (0009, 0011, 0018-0022): per-video cause; owner never sent the Studio numbers; not re-uploading.
- Batch 7 first reel → send the owner a link to judge the new editing.
- Owner to-dos: ntfy subscribe; renew interaction limit by 2027-06-10; cron-job.org token expires ~Dec 2027.

## Scheduled tasks (Claude)
- trig_01JXyzphdzn9u46RBhGo9KxP pipeline tick: `5 */3 * * *` → tick session (Sonnet).
- trig_016MATm4cpDYyVnRUHzKsGYK trend check-in: 07:47 and 19:47 IST.
- trig_01By2QPM1gHvz9zDg2SboNCi editing batch-7 review (every 3 h; deletes itself once batch 7 builds).
- trig_01XzQNxtv4HNxH38Uw58jvL1 Christmas reminder, Dec 17 04:30Z.
- trig_01HPh95U3KXK9aPNmyVLzwdn old tick: disabled, can be deleted.

## Update Dec 22 (read this first)
- **Moving to a Claude Project.** Old long chats are being retired. Archived: thumbnails, breakout study, system auditor, scheduler. Still live: research & scripts, trend watch, editing (handing over to a fresh chat), build runner (night render job), dashboard, pipeline tick (trigger disabled). The Instagram chat could not be archived from here (owner does it in the app).
- **Audience:** always English, US/English viewers first. Foreign topics are fine with a US-relatable angle. Hindi channels are only a source of topics.
- **No more batches** (`research_new_batches: false`). Daily: a free GitHub competitor tracker (25-40 big Shorts channels, config/competitors.yaml) writes 8-12 numbered ideas in status/competitors.md. The owner picks 2-4; only picks go to research → build → post.
- **Editing bar = Zack D. Films** (full 3D, a new shot every 2-4 words, a story with a twist): research/editing/refs/zackd/. A Blender test is under way. Blender 5.3.1 is on the owner's M1 Mac; it renders through the Mac's self-hosted runner, never by attaching the Mac.
- **Night render:** Mac renders wait during the day; the owner taps "Start night render" (or tells the lead "render now") before bed and it runs unattended. A GitHub cloud fallback covers posting deadlines. `builder` is `github` until night mode works, then `mac`.
- **Owner rules:** ask before starting anything; keep usage low; short plain updates; route module work to module chats.
