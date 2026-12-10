# Scheduler: timed jobs that run on time (Dec 10, scheduler chat)

Owner, Dec 10: "Our scheduled tasks need to be on time." GitHub's own cron fired **once** on this repo
(produce, Dec 9 21:35Z). Measured over the 24 h to Dec 10 10:30Z: **5 of 65 slots on time**, the rest
1–3 h late (only when a Claude tick or a push happened to start them) or never.

## Design (owner, Dec 10: "you do all this"): no outside account, no token
| Layer | What starts it | Precision | Depends on |
|---|---|---|---|
| **1. Clock loop (primary)** | `clock.yml` stays up ~5h45m (`reelmaker.clock --loop 345`), sleeps until the next cron minute of any workflow, dispatches whatever is due ~30 s later, then starts its own successor (it waits in the `clock` concurrency group, so exactly one runs) | slot + ~30 s | GitHub Actions only (free: public repo) |
| 2. Claude tick | hourly, step 0a: `reelmaker.clock --ensure-loop` restarts the loop if the chain broke, and dispatches missed slots itself | up to ~1 h late | Claude scheduled task + session |
| 3. GitHub cron | the `schedule:` lines in each workflow (unchanged) | "best effort", has not fired here | GitHub |
| **cron-job.org pinger (set up by the owner, Dec 10)** | starts `clock.yml` every 5 min: its quick `check` job dispatches anything due and starts a new loop only if none runs (so it restarts a broken chain within 5 min; it never cancels the loop) | ~5 min | owner's account + token |

- **The cron lines stay the one place times are set.** The clock reads `schedule:` from each workflow (and
  re-fetches main every wake-up, so a changed time takes effect within 15 min).
- **Idempotent.** The clock only dispatches a slot that has no run (any event) since its time, so extra
  clock runs, GitHub cron waking up, or the tick's backstop don't double-post.
- `clock.yml` has **no** `schedule:` line, so it never depends on GitHub cron.
- Cost: one ubuntu runner held all day, free on a public repo (it would burn minutes on a private one).
  It sleeps between slots, so it is light on GitHub; if GitHub ever objects, switch to the outside pinger.
- Weak spot: GitHub ends any job at 6 h, so the loop hands over at 5h45m; a GitHub outage at that moment
  breaks the chain until the next Claude tick (≤1 h). The watchdog flags a stopped loop.
- YouTube publishing needs none of this: YouTube itself publishes at `publishAt`.

## "On time" per job (`LATE` in `reelmaker/clock.py`)
| Job | Cron (UTC) | On time = first run within |
|---|---|---|
| instagram (slots 12:00 18:30 21:30 IST) | 7 and 67 min after each slot | 10 min |
| watchdog | hourly :40 | 20 min |
| trends | hourly :23 | 20 min |
| stats | 02:23, 06:15, 12:15, 15:15 | 20 min |
| produce (fallback) | :33 every 2 h | 30 min |

The **watchdog** (hourly) lists every slot of the last 3 h that ran later than this or never, and alerts if
the clock loop is not running. `python -m reelmaker.clock --report` prints the last 24 h
slot by slot (`+3.2 min ok`, `MISSED LATE`).

## Alerts to the owner's phone (lead, Dec 10: the owner missed a slot and nobody told them)
Free, no account: **ntfy**. Install the ntfy app (Android/iOS), tap +, subscribe to the topic in
`config/pipeline.json` `ntfy_topic`. Pushed there:
- **late slot**: the clock loop, once per slot that passes its on-time limit (Instagram 10 min, others 20–30);
- **failed Instagram post**: instagram.yml, at once;
- **watchdog problems** appearing or clearing (hourly): includes "clock loop not running", "Claude tick stopped".
The watchdog issue also mentions @ANANT0419 (GitHub app push / email).
Limit: if GitHub Actions itself is down, nothing in GitHub can alert. A dead-man check needs an outside
service (optional: healthchecks.io, free account, pinged by the clock loop; not set up).
The topic name sits in this public repo, so a stranger could read or spam it; alerts hold nothing secret.
Change the name if that ever happens.

## Options compared (all free)
| Option | Precision / reliability | Token lives | Owner setup | Failure modes |
|---|---|---|---|---|
| **Self-renewing clock loop** (chosen) | ~30 s after the slot | none (GITHUB_TOKEN) | none | chain break at hand-over → tick restarts ≤1 h |
| cron-job.org (optional extra) | 1-min granularity, "no guarantee" but punctual in practice; emails on failure; job auto-disabled after 25 failures in a row | in the job's header on cron-job.org | ~5 min, web form | their outage; token expiry → 401s → job disabled (watchdog alerts in 20 min) |
| Cloudflare Workers cron | ~1 min, UTC; 5 triggers/account free; changes take up to 15 min | Worker secret (encrypted) | account + paste a Worker + secret + trigger, ~15 min | same; more moving parts. Good if cron-job.org disappoints |
| Google Apps Script | `everyMinutes(5)`: ~5 min; fixed-time triggers are ±15 min (too loose) | Script property in the owner's Google account | ~5 min (`scripts/pinger.gs`) | Google quota (fine at 288/day); good second pinger |
| Upstash QStash | cron + retries + dead-letter; 10 schedules, 1,000 msgs/day free | Upstash schedule header | account + one schedule | fine; another account to keep |
| Google Cloud Scheduler | very precise | Secret Manager | needs a billing account (card) even for the 3 free jobs | ruled out (card) |
| Vercel Hobby cron / Netlify | Vercel Hobby: once a day, ±1 h; Netlify needs a deployed site | env var | high | ruled out |
| Owner's Mac (launchd) | exact while awake | Keychain | low | off every morning 08:25–08:50 IST and when asleep: backup at most |
| One-shot Claude scheduled tasks per slot | minute granularity, but delivery waits for the session's running turn; Claude sessions restarted for ~4 h on Dec 10 | session's gh | none | many tasks to keep in sync; same single point as layer 3. Ruled out |
| Fixing GitHub cron | GitHub says schedules "can be delayed during high load… some may be dropped"; 5-min floor | — | re-save files | even when working, not exact. Kept as layer 2, not relied on |

## Why GitHub cron didn't fire (not settled)
- Build chat's theory: schedules run as whoever last changed the cron line, and Claude's commits are authored
  `noreply@anthropic.com`. **Weakened:** the one schedule run (produce, Dec 9) shows actor `ANANT0419`
  although Claude authored that file's last change, so GitHub seems to credit the pusher (the owner's token).
- Other candidates: the repo was private until Dec 10 (community reports say schedules effectively don't run in
  private repos on a free personal plan; not in GitHub's docs), and GitHub load dropping runs.
- Re-saving each cron workflow on github.com as the owner (docs/14 'When GitHub cron stops') re-registers the
  schedules after going public; cheap, still worth doing. `python -m reelmaker.clock --report` then shows if
  `schedule` runs appear (layer 1 makes this a nice-to-have, not a need).

## Optional pinger (only if the loop proves flaky; ~10 min, owner's accounts)
1. **Token.** github.com → Settings → Developer settings → Fine-grained tokens → Generate new token.
   Name `reelmaker-clock`, expiry 1 year, Repository access: *Only select repositories* → `reelmaker`,
   Permissions → Repository → **Actions: Read and write** (nothing else). Generate and copy it. Don't paste it in any chat.
2. **cron-job.org.** Sign up (free) → Dashboard → Create cronjob.
   Title `reelmaker clock`; URL `https://api.github.com/repos/ANANT0419/reelmaker/actions/workflows/clock.yml/dispatches`;
   Execution schedule: *Every 5 minutes*.
3. **Advanced** tab: Request method **POST**; Headers:
   `Authorization: Bearer <the token>`, `Accept: application/vnd.github+json`, `Content-Type: application/json`;
   Request body `{"ref":"main"}`. Notifications: on failure → email. Save.
4. **Check:** press *Test run*: it should say **204**. Within a minute the Actions tab shows a `clock` run.

5. (Optional, second pinger) script.google.com → New project → paste `scripts/pinger.gs` → Project settings →
   Script property `GH_TOKEN` = the same token → run `setup` once and allow.

Renew the token before it expires (a year): make a new one, paste it into the cron-job.org header (and the script property).
