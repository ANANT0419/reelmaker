# System map: what depends on what (Dec 11, System auditor chat)

Every moving part of reelmaker, built from the repo and the live GitHub state on 2026-12-11, not from memory.
Machine-readable source: `config/system-map.yaml` (this file is generated from it; edit the YAML, then regenerate).
The daily audit (`reelmaker/audit.py`, `.github/workflows/audit.yml` → `status/audit.json`) colours every node by health;
the dashboard's **System health** section draws this graph. *Needs* = what this part depends on; *Affects* = what breaks with it.

## How the audit works
- **Runs**: daily 09:17 IST (the clock dispatches it), on demand (Actions → audit → Run workflow), and when `status/cleanup-approved.json` is pushed (cleanup).
- **Checks**: consistency (settings vs crons vs code vs docs, the dashboard's Instagram rules vs `instagram.py`), the watchdog of the watchdog (watchdog ran < 2 h ago, clock loop alive, cron-job.org ping < 15 min, tick heartbeat, ntfy up), expiries within 30 days, workflows failing ≥ 3 times in 7 days, leftovers (merged/finished branches, masters and review folders of fully posted reels, old previews, workflows and modules nothing runs, quiet reports, repo size), cost (runner minutes in 24 h, GitHub vs Mac; Instagram publishing quota; YouTube uploads in 24 h).
- **Score**: 100 − 20 per problem − 4 per warning. State: healthy / watch / attention. Phone alert (ntfy) only for problems that are new since the last audit.
- **Nothing is deleted automatically.** Leftovers become `proposals` in `status/audit.json`, each with a reason and an owner chat. The owner approves (dashboard Approve, or a yes in chat → a chat adds the id) in `status/cleanup-approved.json`:
  ```json
  {"approved": ["branch:render/batch1", {"id": "previews:posted", "chat_ok": true}], "done": []}
  ```
  The push runs `audit.yml`, which re-runs the audit and removes only ids that are **still proposed** (so a master whose reel is not on every platform can never go). Items with `needs_ok` (owned by another chat) stay until the entry carries `"chat_ok": true`, set after that chat agrees through its mailbox (`status/reports/<chat>.md`). Code items (`module:`, `workflow:`) are never deleted by the job; a chat removes them. Results land in `done`.
- Objective items need only the owner's yes: masters and review folders of fully posted reels (cleanup.py's own rule), merged branches (nothing lost) and finished batch branches (all their reels posted; ticks own them). The rest also need the owning chat's OK.

## Expiries and renewals
| What | Date | Renew |
|---|---|---|
| cron-job.org GitHub token (fine-grained PAT, Actions r/w) | 2027-12-10 (approx.) | docs/17-scheduler.md 'Optional pinger' step 1, paste into the cron-job.org header |
| Repo interaction limit 'collaborators only' (protects the Mac runner) | 2027-06-10 | Settings → Moderation options → Interaction limits |
| IG_TOKEN (system-user token) | from status/ig_token.json | docs/15-instagram-setup.md steps 4-5 |
| YT_REFRESH_TOKEN (Google OAuth app 'In production': no fixed expiry; dies if unused 6 months or the password changes) | none fixed | docs/07-pipeline.md 'YouTube' step 4 |

## Chats (owners)
| Key | Session |
|---|---|
| lead | session_01JivD5232a2FZqUmyd8fBtv |
| ticks | session_01JivD544Cp1m92G9icir1rU |
| dashboard | session_01JivD552c6qHttsbPjSakM7 |
| instagram | session_01JivD56La7cLyn61TxRX5jw |
| growth | session_01JivD56ZLpZkTsunwhvnjb2 |
| trends | session_01JivD54o13EAAsKtiUDkfaD |
| build | session_01JivD52bF48ZD3rpHFp8vTr |
| scheduler | session_01JivD56631Ck8hwcmwVc6h8 |
| thumbnails | session_01JivD553frCEzutubfUwwBn |
| editing | session_01JivD55ceiegPUhV6DVoiaN |
| breakout | session_01JivD54iuzLX6yuCWTkPiF8 |
| auditor | (this chat; reports in status/reports/auditor.md) |

## Workflows (.github/workflows)
| Part | Trigger | Reads | Writes | Needs | Affects | If it fails | Owner |
|---|---|---|---|---|---|---|---|
| `wf.clock` | workflow_dispatch only: its own successor (loop, ~5h45m) + cron-job.org every 5 min | .github/workflows/*.yml schedule lines, Actions run list | dispatches every scheduled workflow ~30 s after its cron time, ntfy: late slots | mod.clock, svc.github, svc.cronjob, svc.ntfy | wf.audit, wf.watchdog | every timed job (watchdog, trends, stats, instagram, produce fallback, covers-set, audit) runs late or never; the tick restarts it within 1 h | scheduler |
| `wf.produce` | push to main (episodes/*.yaml, episodes/settings/**, config/pipeline.json); cron 33 2-16/2 (fallback); Studio 'Post now' | episodes/*.yaml, episodes/settings/, config/pipeline.json, release master-&lt;id&gt; | episodes/uploads/&lt;id&gt;.json, episodes/published.json, YouTube private upload + publishAt, deletes master-&lt;id&gt; when all platforms done | mod.produce, mod.posting, mod.master, mod.upload, mod.cleanup, svc.youtube, data.config, data.episodes, gh.masters |  | nothing new reaches YouTube; the scheduled buffer drains (18 ahead ≈ 6 days at 3/day) | lead |
| `wf.render-check` | push to render/** (episodes, review/request.txt, reelmaker/**) | episodes/*.yaml, review/request.txt, config/pipeline.json builder (from main) | review/&lt;id&gt;/ sheets (branch + main), release master-&lt;id&gt;, previews branch, ~/Desktop/reelmaker on the Mac | mod.scout, mod.produce, mod.review, mod.master, mac.runner, svc.wikimedia, svc.unsplash, svc.openverse | gh.previews | no new reels get built; batches stall at scouting/building | build |
| `wf.instagram` | cron 7 and 67 min after each Instagram slot (37 6,7 / 7 13,14 / 7 16,17 UTC), via the clock | episodes/uploads/, config/pipeline.json, status/stats.json, release master-&lt;id&gt;, status/covers/ | episodes/uploads/&lt;id&gt;.json instagram, Instagram Reel, ntfy on failure, deletes master-&lt;id&gt; | mod.instagram, mod.upload, mod.cleanup, svc.instagram, svc.ntfy, gh.masters, data.config |  | Instagram stops posting; masters pile up | instagram |
| `wf.instagram-token` | cron 17 3 1 * * (monthly); clock skips it | IG_TOKEN, SECRETS_PAT | status/ig_token.json, secret IG_TOKEN (if SECRETS_PAT) | mod.upload, mod.instagram, svc.instagram | status.ig_token | a 60-day token would lapse (today's token never expires, so: nothing) | instagram |
| `wf.instagram-check` | manual | IG_TOKEN | log only | mod.upload, svc.instagram |  | nothing (diagnostic) | instagram |
| `wf.watchdog` | cron 40 * * * * via the clock | status/tick.json, Actions runs, config/pipeline.json, episodes/uploads/, status/ig_token.json | status/watchdog.json, GitHub issue 'reelmaker needs attention' (label watchdog), ntfy when problems change, restarts the clock loop | mod.watchdog, mod.clock, mod.notify, svc.ntfy, wf.clock | status.watchdog | problems go unnoticed until the daily audit; dashboard alert box goes stale | scheduler |
| `wf.trends` | cron 23 * * * * via the clock | research/calendar.yaml, config/trends, Wikipedia pageviews, news, YouTube, Instagram | status/trends.json, issues labelled trend, topics/requests.yaml | mod.trends, svc.youtube, svc.instagram, svc.wikimedia | status.trends | no trend radar; specials are found late | trends |
| `wf.stats` | cron 23 2 + 15 6,12,15 (07:53, 11:45, 18:15, 21:15 IST) via the clock | episodes/uploads/, YouTube Data + Analytics API | status/stats.json | mod.stats, svc.youtube | status.stats | Instagram picks by stale views per hour; dashboard library numbers go stale | growth |
| `wf.covers-set` | cron 41 */2 via the clock | episodes/*.yaml, episodes/uploads/ | status/covers/&lt;id&gt;.jpg, status/covers.json, YouTube thumbnail | mod.cover, mod.photos, svc.youtube, svc.wikimedia | status.covers | YouTube keeps auto thumbnails; Instagram cover_url missing | thumbnails |
| `wf.schedule-public` | manual | episodes/uploads/ | episodes/uploads/ publish_at, YouTube publishAt | mod.upload, svc.youtube |  | nothing (repair tool) | lead |
| `wf.masters` | manual (put/check/clean) | episodes/*.yaml | releases master-&lt;id&gt; | mod.master, mod.cleanup |  | nothing (repair tool) | lead |
| `wf.audit` | cron 47 3 * * * (09:17 IST) via the clock; manual; push of status/cleanup-approved.json (runs the cleanup) | config/system-map.yaml, everything below | status/audit.json, ntfy on new real problems, deletes only approved items | mod.audit, mod.notify, svc.ntfy, wf.clock | status.audit | nobody checks the checkers; leftovers pile up | auditor |

## Python modules (reelmaker/)
| Part | Trigger | Reads | Writes | Needs | Affects | If it fails | Owner |
|---|---|---|---|---|---|---|---|
| `mod.produce` | wf.produce, wf.render-check | episodes/*.yaml | out/, episodes/published.json | mod.compose, mod.narrate, mod.score, mod.photos, mod.maptiles, mod.master, mod.posting, mod.upload | wf.produce, wf.render-check | builds and uploads | lead |
| `mod.posting` | imported | config/pipeline.json, episodes/settings/, episodes/uploads/ |  | data.config | mod.audit, mod.cleanup, mod.instagram, mod.produce, mod.watchdog, wf.produce | slots, buffer, platform lists for produce, instagram, watchdog, cleanup | lead |
| `mod.upload` | imported | YT_* secrets, IG_TOKEN | episodes/uploads/&lt;id&gt;.json | svc.youtube, svc.instagram | mod.cover, mod.instagram, mod.produce, mod.stats, wf.instagram, wf.instagram-check, wf.instagram-token, wf.produce, wf.schedule-public | every upload | lead |
| `mod.instagram` | wf.instagram | episodes/uploads/, status/stats.json, config/pipeline.json | episodes/uploads/&lt;id&gt;.json | mod.posting, mod.upload, mod.master, mod.cleanup | mod.watchdog, wf.instagram, wf.instagram-token | Instagram posting; dashboard forecast copies its rules | instagram |
| `mod.master` | imported | episodes/*.yaml | releases master-&lt;id&gt; | svc.github | mod.instagram, mod.produce, wf.masters, wf.produce, wf.render-check | render-once; posting re-renders on GitHub | lead |
| `mod.cleanup` | after each post | episodes/published.json, episodes/uploads/ | deletes master-&lt;id&gt;, review/&lt;id&gt;/ | mod.posting | mod.audit, mod.instagram, wf.instagram, wf.masters, wf.produce | masters and review folders pile up | lead |
| `mod.clock` | wf.clock, wf.watchdog, tick step 0a | .github/workflows/*.yml | workflow dispatches | svc.github | mod.audit, mod.watchdog, wf.clock, wf.watchdog | timed jobs | scheduler |
| `mod.watchdog` | wf.watchdog | status/tick.json, status/ig_token.json | status/watchdog.json | mod.clock, mod.posting, mod.instagram, mod.notify | wf.watchdog | hourly alerts | scheduler |
| `mod.notify` | imported | config/pipeline.json ntfy_topic | ntfy push | svc.ntfy | mod.audit, mod.watchdog, wf.audit, wf.watchdog | phone alerts | scheduler |
| `mod.trends` | wf.trends | research/calendar.yaml | status/trends.json | svc.wikimedia, svc.youtube, svc.instagram | wf.trends | trend radar | trends |
| `mod.stats` | wf.stats | episodes/uploads/ | status/stats.json | svc.youtube, mod.upload | wf.stats | views, Instagram pick order | growth |
| `mod.cover` | wf.covers-set | episodes/*.yaml | status/covers/ | mod.photos, mod.upload | wf.covers-set | custom thumbnails | thumbnails |
| `mod.scout` | wf.render-check | episodes/*.yaml photos_wanted | review/&lt;id&gt;/photos/ | mod.sources, mod.photos | wf.render-check | photo candidates | build |
| `mod.sources` | imported |  |  | mod.commons, svc.wikimedia, svc.openverse, svc.unsplash | mod.photos, mod.scout | scouting beyond Commons | build |
| `mod.photos` | imported |  | photo cache | mod.commons, mod.sources, svc.wikimedia, svc.unsplash | mod.cover, mod.produce, mod.scout, wf.covers-set | every build | build |
| `mod.commons` | imported |  |  | svc.wikimedia | mod.build, mod.photos, mod.sources | photos | build |
| `mod.review` | wf.render-check | out/ | review/&lt;id&gt;/sheet.jpg |  | wf.render-check | contact sheets the tick checks | build |
| `mod.compose` | mod.produce | style/stylesheet.yaml, reelmaker/templates | out/&lt;id&gt;/upload.mp4 | mod.pieces, mod.scenes, mod.edit | mod.produce | rendering (render code: editing chat only) | editing |
| `mod.pieces` | imported |  |  |  | mod.compose | set-pieces | editing |
| `mod.scenes` | imported |  |  |  | mod.compose | animated scenes | editing |
| `mod.edit` | imported |  |  |  | mod.compose, mod.score | cuts and mix | editing |
| `mod.narrate` | imported | models/ | voice + word times | mod.voice | mod.produce | voice | lead |
| `mod.voice` | imported | models/ (Kokoro) |  |  | mod.build, mod.narrate | voice | lead |
| `mod.score` | imported |  | music + sfx | mod.edit | mod.produce | music | lead |
| `mod.maptiles` | imported | EOX tiles |  |  | mod.produce | map shots | lead |
| `mod.dots` | CLI (ticks, research) | research/anchors.yaml | stdout |  |  | research leads | ticks |
| `mod.audit` | wf.audit | config/system-map.yaml, Actions runs, branches, releases, status/* | status/audit.json | mod.clock, mod.posting, mod.cleanup, mod.notify | wf.audit | the audit | auditor |
| `mod.build` | nothing (v0 CLI, README only) | episodes/*.yaml | out/ | mod.render, mod.voice, mod.commons |  | nothing | lead |
| `mod.render` | only mod.build (v0 ffmpeg Ken Burns) |  |  |  | mod.build | nothing | lead |

## Files, branches, releases, secrets
| Part | Trigger | Reads | Writes | Needs | Affects | If it fails | Owner |
|---|---|---|---|---|---|---|---|
| `data.config` | owner via dashboard |  | config/pipeline.json |  | mod.posting, wf.instagram, wf.produce | slots, buffer, pause, Instagram on/off, builder, ntfy topic | dashboard |
| `data.episodes` | ticks, batch/trend chats |  | episodes/*.yaml, episodes/settings/, episodes/uploads/, episodes/published.json |  | wf.produce | what gets built and posted | ticks |
| `status.tick` | every Claude tick |  | status/tick.json | claude.ticks |  | watchdog says the tick stopped | ticks |
| `status.watchdog` | wf.watchdog |  | status/watchdog.json | wf.watchdog | dash.control-room | dashboard alert box | scheduler |
| `status.stats` | wf.stats |  | status/stats.json | wf.stats | dash.control-room | Instagram pick order, dashboard library | growth |
| `status.trends` | wf.trends |  | status/trends.json | wf.trends | claude.trend-watch | dashboard trends | trends |
| `status.covers` | wf.covers-set |  | status/covers/, status/covers.json | wf.covers-set |  | Instagram cover | thumbnails |
| `status.ig_token` | wf.instagram-token |  | status/ig_token.json | wf.instagram-token |  | token expiry warning | instagram |
| `status.audit` | wf.audit |  | status/audit.json | wf.audit | dash.control-room | dashboard System health | auditor |
| `status.reports` | every chat |  | status/reports/*.md |  |  | lead loses the picture | lead |
| `gh.masters` | wf.render-check puts, cleanup deletes |  | releases master-&lt;id&gt; (full video) | svc.github | wf.instagram, wf.produce | posting re-renders on GitHub (slow) or fails | lead |
| `gh.render-branches` | ticks, trend chat, editing/thumbnail chats |  | render/* |  |  | builds | ticks |
| `gh.previews` | wf.render-check |  | previews (one commit, 720p mp4 per reel) | wf.render-check |  | dashboard 'Watch preview' | dashboard |
| `gh.secrets` | owner |  | YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, IG_TOKEN, SECRETS_PAT, UNSPLASH_ACCESS_KEY, OPENVERSE_CLIENT_ID, OPENVERSE_CLIENT_SECRET, FLICKR_API_KEY, PEXELS_API_KEY, FB_APP_ID, FB_APP_SECRET, vars: IG_API, IG_USER_ID, WIKIMEDIA_CONTACT, REVIEW_RUNNER |  | svc.instagram, svc.youtube | uploads (YT_*), Instagram (IG_*), Mac builds (REVIEW_RUNNER) | lead |

## Dashboard, Mac, Claude chats and tasks
| Part | Trigger | Reads | Writes | Needs | Affects | If it fails | Owner |
|---|---|---|---|---|---|---|---|
| `dash.control-room` | owner opens anant0419.github.io/reelmaker-studio | status/*, episodes/, config/pipeline.json, Actions runs | config/pipeline.json, episodes/settings/&lt;id&gt;.json, topics/requests.yaml, status/cleanup-approved.json | svc.github, status.watchdog, status.stats, status.audit |  | owner steers blind | dashboard |
| `mac.runner` | self-hosted runner anants-macbook-air, label reelmaker-mac |  | ~/Desktop/reelmaker |  | wf.render-check | builds when builder=mac (offline daily 08:25-08:50 IST) | build |
| `claude.ticks` | scheduled task 'reelmaker pipeline tick' trig_01JXyzphdzn9u46RBhGo9KxP (hourly :05) | docs/14-continuous.md | status/tick.json, episodes/, render/* | svc.github | status.tick | no new batches; clock loop backstop | ticks |
| `claude.trend-watch` | scheduled task 'Trend watch check-in' trig_016MATm4cpDYyVnRUHzKsGYK (07:17 13:17 19:17 01:17 IST) | status/trends.json | status/reports/trends.md | status.trends |  | trends not raised to the owner | trends |
| `claude.editing-checkin` | scheduled task trig_01By2QPM1gHvz9zDg2SboNCi (every 3 h :21; delete itself after batch 7 builds) | docs/14-continuous.md | render/<batch7> |  |  | batch 7 stays held | editing |
| `claude.xmas-reminder` | one-shot trig_01XzQNxtv4HNxH38Uw58jvL1 at 2026-12-17 04:30Z |  |  |  |  | Christmas batch question | trends |

## Outside services
| Part | Trigger | Reads | Writes | Needs | Affects | If it fails | Owner |
|---|---|---|---|---|---|---|---|
| `svc.github` | - |  |  |  | claude.ticks, dash.control-room, gh.masters, mod.clock, mod.master, wf.clock | everything automatic | lead |
| `svc.youtube` | YouTube Data API v3 + Analytics (YT_REFRESH_TOKEN, full youtube scope) |  |  | gh.secrets | mod.stats, mod.trends, mod.upload, wf.covers-set, wf.produce, wf.schedule-public, wf.stats, wf.trends | uploads, schedules, stats, covers, trends(YT) | growth |
| `svc.instagram` | Graph API (IG_API vars, IG_TOKEN), 100 posts/24 h |  |  | gh.secrets | mod.trends, mod.upload, wf.instagram, wf.instagram-check, wf.instagram-token, wf.trends | Instagram posts, trends(IG) | instagram |
| `svc.cronjob` | owner's cron-job.org job, every 5 min, POST clock.yml dispatch |  |  |  | wf.clock | clock chain restart within 5 min (the tick still restarts it within 1 h) | scheduler |
| `svc.ntfy` | ntfy.sh topic from config ntfy_topic |  |  |  | mod.notify, wf.audit, wf.clock, wf.instagram, wf.watchdog | phone alerts (issue + dashboard still show problems) | scheduler |
| `svc.wikimedia` | Commons API + pageviews (vars.WIKIMEDIA_CONTACT) |  |  |  | mod.commons, mod.photos, mod.sources, mod.trends, wf.covers-set, wf.render-check, wf.trends | photos, trend radar | build |
| `svc.unsplash` | UNSPLASH_ACCESS_KEY, 50 req/h, fallback only |  |  |  | mod.photos, mod.sources, wf.render-check | fallback photos | build |
| `svc.openverse` | anonymous (throttled) unless OPENVERSE_* secrets |  |  |  | mod.sources, wf.render-check | extra photo candidates | build |

## Dashboard: "System health" section (brief for the dashboard chat, owner-approved Dec 11)
A main, prominent section of the control room. Data: `status/audit.json` (fields: `score`, `state` healthy|watch|attention, `summary`, `findings[{id,area,level,text,node}]`, `nodes{id: ok|warn|bad}`, `expiries[{id,what,date,days_left,renew,node}]`, `recurring[{workflow,failures,branches,last,url}]`, `proposals[{id,kind,target,reason,owner,needs_ok,size_mb}]`, `approved_pending`, `cost{github_min,mac_min,by_workflow_min,youtube_uploads_24h,instagram_posts_24h,instagram_quota}`) and `config/system-map.yaml` (edges = `depends`; "affects" = reverse edges, transitively).
1. Overall score and state, one line of summary, the newest audit time.
2. The dependency map as an interactive graph, nodes coloured by `nodes` health; click a node → its trigger, what it needs, everything it affects, its findings, its owner chat.
3. Expiries with a countdown (days_left), renew instructions on click.
4. Cleanup proposals with **Approve** buttons: Approve appends the id to `status/cleanup-approved.json` (`{"approved": [...], "done": [...]}`; create if missing). That push runs `audit.yml` cleanup, which deletes only ids the audit still proposes. Items with `needs_ok` show "needs <chat> OK" (the job keeps them waiting until `chat_ok`). Show `done` results.
5. Recurring failures (workflow, count, branches, link).
6. A "Run audit now" button (workflow_dispatch `audit.yml`).
This adds one write path for the dashboard (`status/cleanup-approved.json`); note it in `docs/08-studio.md` and CLAUDE.md's control-room line. Phone alerts stay in the audit (ntfy, new real problems only).
