# How chats are split (Dec 2026)

Long chats fill up and lose detail. Work is split by module (`docs/12-modules.md`), one chat per job,
each started with a short prompt and finished with a handoff in `docs/10-status.md`.

| Chat | Owns | Starts from |
|---|---|---|
| **Lead chat** (one at a time) | Plans, decides what's next, starts the other chats, keeps `docs/10-status.md` | `docs/10-status.md` |
| **Pipeline tick** (scheduled, every 3 h, fresh session; Sonnet) | Moves every batch one step: research → photos → build → checks → ready (`docs/14-continuous.md`) | `docs/14-continuous.md` |
| **Batch chat** (one per batch, e.g. "Temple batch 2") | Modules 2-3 + 9 for its episodes: research, script, photo picks, build, fix, report | its episodes + `docs/09-research-method.md` |
| **Studio chat** | Module 12 (`studio/index.html`, copy in `reelmaker-studio`) | `docs/08-studio.md` |
| **Module chat** (as needed, e.g. "Photos module", "Voice: test CosyVoice2") | One module's upgrade | `docs/12-modules.md` row + its files |

Rules
- A chat works on its own branch and merges to `main` only its own files.
- Before it ends, it writes what changed and what's next into `docs/10-status.md` (2-5 lines).
- Masters are never re-rendered by code upgrades (render once; `reelmaker/master.py`).
- The lead chat can message other chats (send_message) and start new ones (create_session); the owner
  only needs to talk to the lead chat.

Prompt to start a new lead chat: "continue reelmaker as lead: read docs/22-lead-handover.md, docs/13-chats.md and docs/10-status.md".

**Chat-length rule (owner, Dec 11):** when a chat gets long, it writes a handover note and moves to a fresh chat (details in docs/22-lead-handover.md).

## Rule (owner, Dec 10)
The lead chat does not do module work. When the owner brings a task there, the lead's first move is to name the module chat that owns it (or start one), send it the brief, and tell the owner to continue there. The lead only takes demands, decides, wires chats together and relays updates.

## Current chats (Dec 10)
- **Lead**: this one (session_01JivD521T4iUPFR8dJW49Zw; lead #2 since Dec 11, replaced session_01JivD5232a2FZqUmyd8fBtv): decisions, fixes, wiring.
- **Reelmaker: pipeline ticks (24/7)** (session_01JivD544Cp1m92G9icir1rU): every 3 h (Sonnet, owner Dec 11): heartbeat, clock, builds to ready, ledger; asks the research chat for new batches instead of researching. Fed by the scheduled task.
- **Reelmaker: Mission Control dashboard** (session_01JivD552c6qHttsbPjSakM7): replaces the old Studio; mockups first.
- **Reelmaker: Instagram** (session_01JivD56La7cLyn61TxRX5jw): Instagram Reels posting at the slot times; owner does the Meta login.
- **YouTube access and stats** (`reelmaker/stats.py`, `stats.yml`, the full-scope login): owned by the growth chat from now on.
- **Reelmaker: growth & algorithm study** (session_01JivD56ZLpZkTsunwhvnjb2): how Shorts/Reels ranking works, niche numbers, next-batch advice in docs/15-growth.md.
- **Reelmaker: trends & specials** (session_01JivD54o13EAAsKtiUDkfaD): trend radar (`reelmaker/trends.py`, `trends.yml`, `status/trends.json`), special batches of 4-5 on `render/trend-<slug>` after the owner's yes, special posting slots (`docs/16-trends.md`).
- **Reelmaker: build runner (Mac ↔ GitHub cloud)** (session_01JivD52bF48ZD3rpHFp8vTr): tests cloud builds and a `builder` switch; stays on the Mac until the owner flips it.
- **Reelmaker: on-time scheduler** (session_01JivD56631Ck8hwcmwVc6h8): GitHub cron, the clock backstop, external exact-time triggers (docs/17-scheduler.md).
- **Reelmaker: thumbnails & CTR** (session_01JivD553frCEzutubfUwwBn): Shorts/Reels covers, first frame, CTR study (docs/18-thumbnails.md, mailbox thumbnails.md).
- **Reelmaker: editing & motion** (session_01JivD55ceiegPUhV6DVoiaN): editing level (study of @LENSGRAPHER Shorts), camera moves, transitions, more visuals per photo (docs/19-editing.md, mailbox editing.md).
- **Reelmaker: breakout study** (session_01JivD54iuzLX6yuCWTkPiF8; done Dec 11, no check-ins): why Shorts channels explode; scored checklist for every aspect of a Short (docs/20-breakout.md, mailbox breakout.md).
- **Reelmaker: system auditor** (session_01JivD54s8M3L2S4ytGzx36z): dependency map (docs/21-system-map.md, config/system-map.yaml), daily audit (status/audit.json): consistency, watchdog-of-watchdog, expiries, recurring failures, cleanup proposals (deleted only after owner approval). Main 'System health' section of the dashboard. Mailbox auditor.md.
- **Reelmaker: shower thoughts** (session_01JivD55Bh3jHPNYKzRDKiBx): started by the breakout chat; on hold by the owner (Dec 11). Mailbox showerthoughts.md.
- **Reelmaker: frame study (Mac)** (session_01JivD521zJaasArXHeWugdZ): frame study of 6 hit Shorts on the owner's Mac; done; reports via status/reports/breakout.md (can't message).
- **Reelmaker: research & scripts** (session_01JivD56MrG6GMb3vTWgwFwh, Opus, high effort): all research, scripts, cover lines, per-sentence visuals and photo scouting for batches and trend specials; the tick and the trend chat hand work to it (owner, Dec 11). Mailbox research.md.

Model balance (owner, Dec 11, Pro plan): Opus for research, studies and the lead; Sonnet (set by the owner) for the tick (every 3 h), scheduler, dashboard and build runner; trend check-ins 2 a day; finished studies stop their check-ins; recurring checks run as GitHub workflows, not Claude.
New chats: start them in the cloud with the repo selected.

## Reporting back to the lead chat (every branch chat)
Branch chats report results to the lead chat (session_01JivD521T4iUPFR8dJW49Zw) with send_message. A new cloud chat is blocked from that at first ("elevated_session_untrusted_device"). Found by the dashboard chat, Dec 10:
1. Early on, try `send_message` to the lead, e.g. "started: <job>".
2. If refused, call `confirm_repository_trust` with the `content_digest` the refusal names. The owner gets a card in the Claude app and taps allow. There may be two cards in a row: "trust what's attached" (repository_trust_required; its digest can come from `list_computer_folders`), then "reach my other sessions". Retry the send after each.
3. Never call `request_computer_folder` in a branch chat: a session that asks for a computer can no longer reach other sessions. Attaching a new repo clears the approval, so ask again after that.
4. **Always also write it to the repo:** append to `status/reports/<chat>.md` on `main` (format in `status/reports/README.md`). This works for every chat, including one that can never message (a session that was connected to the owner's Mac, e.g. the Instagram chat). The lead reads `status/reports/` at the start of every turn.
Put a line pointing here in every new chat's start prompt.
4. A chat that had to attach the owner's Mac (e.g. the Instagram chat, to see the Meta login screens) can never message other sessions. It reports by committing to `docs/10-status.md` on `main` instead; **the lead reads that file at the start of each turn** and never asks the owner to carry messages.

## Dec 25: moving to a Claude Project
The current chat list, statuses and handovers are in **docs/00-START-HERE.md §6**. The table above is the Dec 11 history.
