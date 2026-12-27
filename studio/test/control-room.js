// Playwright check of studio/index.html against the real repo files, served as a fake api.github.com.
// Nothing reaches GitHub: every request is answered here, and writes only change the in-memory copy.
//   node studio/test/control-room.js [outdir]      (screenshots of every section and state)
const {chromium} = require("playwright");
const fs = require("fs"), path = require("path"), crypto = require("crypto"), {execSync} = require("child_process");
const ROOT = path.resolve(__dirname, "../.."), FX = path.join(__dirname, "fixtures");
const OUT = path.resolve(process.argv[2] || path.join(ROOT, "studio/test/shots"));
fs.mkdirSync(OUT, {recursive: true});
const REPO = "owner/reelmaker";
const PAGE = process.env.PAGE || "file://" + path.join(ROOT, "studio/index.html");   // PAGE=https://… tests the hosted copy

function repoFiles(){                       // path -> text, for the folders the page reads
  const files = {};
  const list = execSync("git ls-files episodes status config docs/14-continuous.md topics studio/index.html", {cwd: ROOT}).toString().trim().split("\n");
  for (const p of list) files[p] = fs.readFileSync(path.join(ROOT, p), "utf8");
  return files;
}
const sha = t => crypto.createHash("sha1").update(t).digest("hex");

async function scenario(browser, name, {clock, mutate, delay = 0, status, token = "t", viewport = {width:1440, height:900}, actions} = {}){
  const files = repoFiles();
  let runs = JSON.parse(fs.readFileSync(path.join(FX, "runs.json"))).workflow_runs;
  let issues = JSON.parse(fs.readFileSync(path.join(FX, "issues.json")));
  const branches = JSON.parse(fs.readFileSync(path.join(FX, "branches.json")));
  const st = {files, runs, issues, branches, writes: []};
  if (clock) st.runs = st.runs.filter(r => Date.parse(r.created_at) <= Date.parse(clock));
  if (mutate) mutate(st);
  const blobs = {}; for (const [p, t] of Object.entries(st.files)) blobs[sha(t)] = t;
  const ctx = await browser.newContext({viewport, deviceScaleFactor: viewport.width < 600 ? 3 : 2});
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(String(e)));
  page.on("console", m => { if (m.type() === "error" && !/i\.ytimg\.com|404|403/.test(m.text())) errors.push(m.text()); });
  if (clock) await page.clock.install({time: new Date(clock)});
  await page.addInitScript(([repo, token]) => { if (token) { localStorage.setItem("rm.repo", repo); localStorage.setItem("rm.token", token); } }, [REPO, token]);
  await page.route("https://i.ytimg.com/**", async route => {        // thumbnails: the small local copies, else 404 (like a private video)
    const m = route.request().url().match(/vi\/([\w-]+)\//);
    const up = Object.entries(st.files).find(([p, t]) => p.startsWith("episodes/uploads/") && m && t.includes(m[1]));
    const f = up && path.join(ROOT, "studio/mockups/thumbs", path.basename(up[0], ".json") + ".jpg");
    if (f && fs.existsSync(f)) return route.fulfill({path: f, contentType: "image/jpeg"});
    return route.fulfill({status: 404, body: ""});
  });
  await page.route("https://api.github.com/**", async route => {
    const req = route.request(), u = new URL(req.url()), p = u.pathname.replace("/repos/" + REPO, "");
    if (delay) await new Promise(r => setTimeout(r, delay));
    if (status) return route.fulfill({status, body: JSON.stringify({message: "Bad credentials"}), contentType: "application/json"});
    let m0;
    const json = (o, s = 200) => route.fulfill({status: s, body: JSON.stringify(o), contentType: "application/json"});
    if (u.pathname === `/repos/${REPO}-private/contents/status/stats.json`) {   // our numbers live in the private repo
      const t = st.files["private/status/stats.json"];
      return t ? json({sha: sha(t), content: Buffer.from(t).toString("base64")}) : json({message: "Not Found"}, 404);
    }
    if (p === "") return json({full_name: REPO});
    if (p === "/actions/runs") return json({workflow_runs: (u.searchParams.get("page") || "1") === "1" ? st.runs : []});
    if (p === "/actions/workflows/render-check.yml/runs") return json({workflow_runs: st.runs.filter(r => (r.path || "").endsWith("render-check.yml"))});
    if ((m0 = p.match(/^\/actions\/runs\/(\d+)\/jobs$/))) { const r = st.runs.find(x => String(x.id) === m0[1]); return json({jobs: r && r.job_started_at ? [{started_at: r.job_started_at}] : []}); }
    if (p === "/actions/workflows/instagram.yml/runs") return json({workflow_runs: st.igRuns || []});
    if (p === "/actions/workflows/clock.yml/runs") return json({workflow_runs: st.clockRuns || []});
    if (p === "/commits") return json(st.tickCommits || []);
    if (p === "/issues" && st.issuesForbidden) return json({message: "Resource not accessible by personal access token"}, 403);
    if (p === "/issues") { const lbl = u.searchParams.get("labels"); return json(st.issues.filter(i => !lbl || (i.labels||[]).some(l => l.name === lbl))); }
    if (p === "/branches") return json(st.branches);
    if ((m0 = p.match(/^\/actions\/workflows\/([\w.-]+)\/dispatches$/)) && req.method() === "POST") { st.dispatched = m0[1]; return route.fulfill({status: 204, body: ""}); }
    let m;
    if ((m = p.match(/^\/git\/blobs\/(\w+)$/))) return blobs[m[1]] != null ? route.fulfill({status: 200, body: blobs[m[1]]}) : json({message: "Not Found"}, 404);
    if ((m = p.match(/^\/contents\/(.+)$/))) {
      const fp = decodeURIComponent(m[1]);
      if (req.method() === "PUT") {
        const body = JSON.parse(req.postData()), cur = st.files[fp];
        if (cur != null && body.sha !== sha(cur)) return json({message: "sha does not match"}, 409);
        const text = Buffer.from(body.content, "base64").toString("utf8");
        st.files[fp] = text; blobs[sha(text)] = text; st.writes.push({path: fp, message: body.message, text});
        return json({content: {sha: sha(text)}, commit: {sha: sha(text + "c"), html_url: "https://github.com/" + REPO + "/commit/" + sha(text + "c")}});
      }
      if (st.files[fp] != null) return json({type: "file", path: fp, sha: sha(st.files[fp]), encoding: "base64", content: Buffer.from(st.files[fp]).toString("base64")});
      const kids = Object.keys(st.files).filter(k => k.startsWith(fp + "/") && !k.slice(fp.length + 1).includes("/"));
      if (kids.length) return json(kids.map(k => ({name: path.basename(k), path: k, sha: sha(st.files[k]), type: "file"})));
      return json({message: "Not Found"}, 404);
    }
    return json({message: "Not Found: " + p}, 404);
  });
  await page.goto(PAGE);
  const res = {page, st, errors, ctx};
  if (actions) await actions(res);
  return res;
}
const shot = async (page, file, sel) => { await page.waitForTimeout(700); if (sel) await page.locator(sel).first().screenshot({path: path.join(OUT, file)}); else await page.screenshot({path: path.join(OUT, file)}); console.log("  shot", file); };
const openAll = async page => { await page.evaluate(() => document.querySelectorAll(".drawer").forEach(d => d.classList.add("open"))); await page.waitForTimeout(650); };
const ready = async (page, open = true) => { await page.waitForSelector("#h-tick:not(.skel)", {timeout: 15000}); if (open) await openAll(page); };
let failures = 0;
const check = (ok, msg) => { console.log((ok ? "  ok   " : "  FAIL ") + msg); if (!ok) failures++; };

(async () => {
  const browser = await chromium.launch();
  const DEC9 = "2026-12-09T17:20:00Z";          // real data at a moment when 0018-0022 were scheduled
  // Pin the repo as it was on Dec 9 evening, so the checks don't drift as the pipeline moves on.
  const dec9 = st => {
    st.files["status/tick.json"] = JSON.stringify({at: "2026-12-09T17:02:00Z", by: "tick", summary: "batch 2 checked and ready; 0018-0022 uploading"});
    st.files["config/pipeline.json"] = JSON.stringify({_about: "pinned for the test", youtube_slots_ist: ["07:00", "08:15", "09:30", "10:45", "18:00", "19:15", "20:30", "21:45"], buffer_min: 10, buffer_max: 15, paused: false, watchdog_stale_hours: 3}, null, 1);
    delete st.files["status/watchdog.json"];
    for (const k of Object.keys(st.files)) if (/^episodes\/uploads\/\d{4}\.json$/.test(k) && JSON.parse(st.files[k]).youtube.at * 1000 > Date.parse(DEC9)) delete st.files[k];
    st.files["episodes/published.json"] = JSON.stringify(JSON.parse(st.files["episodes/published.json"]).filter(id => +id < 23));
    for (const k of Object.keys(st.files)) if (/^episodes\/\d{4}-.*\.yaml$/.test(k) && +k.slice(9, 13) >= 23) st.files[k] = st.files[k].replace(/^status: ready/m, "status: draft");
  };

  console.log("1. now, real data");
  let s = await scenario(browser, "now");
  await ready(s.page, false); await shot(s.page, "00-now-calm.png"); await s.page.screenshot({path: path.join(OUT, "00-now-calm-full.png"), fullPage: true});
  await s.page.click("#dr-mac .dh"); await s.page.waitForTimeout(700); await shot(s.page, "00-drawer-open.png");
  check(await s.page.locator("#dr-mac.open").count() === 1, "a section opens on click");
  await openAll(s.page); await shot(s.page, "01-now-overview.png"); await s.page.screenshot({path: path.join(OUT, "01-now-full.png"), fullPage: true});
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("2. Dec 9 evening, five reels scheduled");
  s = await scenario(browser, "dec9", {clock: DEC9, mutate: dec9});
  await ready(s.page);
  await shot(s.page, "02-dec9-overview.png");
  await s.page.screenshot({path: path.join(OUT, "02-dec9-full.png"), fullPage: true});
  for (const [sel, f] of [["#health", "s-health.png"], [".hero", "s-next-and-calendar.png"], ["#queue", "s-queue-and-controls.png"], ["#production", "s-production.png"], ["#library", "s-library.png"]]) await shot(s.page, f, sel);
  const cd1 = await s.page.textContent("#cd"); await s.page.clock.runFor(3000); const cd2 = await s.page.textContent("#cd");
  check(cd1 !== cd2, `countdown ticks (${cd1} → ${cd2})`);
  check((await s.page.locator(".q tr").count()) >= 5, "queue lists the scheduled reels");
  check(/Safe to close now/.test(await s.page.textContent("#macpill")), "top bar says safe when nothing builds");
  const say = await s.page.textContent("#say"); check(/[5-9] reels are scheduled/.test(say), "status line counts the scheduled reels: " + say);
  // controls: remove a slot, change buffer, save (fake API)
  await s.page.click('#slots button[aria-label="Remove 21:45"]');
  await s.page.click('.step button[data-k="buffer_max"][data-d="1"]');
  check(/remove 21:45/.test(await s.page.textContent("#diff")), "unsaved diff shows the change");
  check(/7 reels a day/.test(await s.page.textContent("#readout")), "readout explains 7 a day");
  await shot(s.page, "s-controls-dirty.png", "#controls");
  await s.page.click("#save"); await s.page.waitForTimeout(500);
  const w = s.st.writes.find(x => x.path === "config/pipeline.json"); const cfg = w && JSON.parse(w.text);
  check(cfg && !cfg.youtube_slots_ist.includes("21:45") && cfg.buffer_max === 16 && cfg._about && cfg.watchdog_stale_hours === 3, "config saved, other keys kept");
  await shot(s.page, "s-saved-toast.png");
  // request a reel
  await s.page.fill("#reqtopic", "Why Chola bronzes were cast in one pour"); await s.page.click("#reqsend"); await s.page.waitForTimeout(500);
  const rq = s.st.writes.find(x => x.path === "topics/requests.yaml");
  check(rq && /kind: idea/.test(rq.text) && /Chola bronzes/.test(rq.text) && rq.text.startsWith("# Reel requests"), "request appended in the existing format");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("3. sha conflict on save is retried");
  s = await scenario(browser, "conflict", {clock: DEC9, mutate: dec9});
  await ready(s.page);
  s.st.files["config/pipeline.json"] = s.st.files["config/pipeline.json"].replace('"watchdog_stale_hours": 3', '"watchdog_stale_hours": 4');   // someone else edits first
  await s.page.click('#pause'); await s.page.click("#save"); await s.page.waitForTimeout(600);
  const w2 = s.st.writes.find(x => x.path === "config/pipeline.json"); const c2 = w2 && JSON.parse(w2.text);
  check(c2 && c2.paused === true && c2.watchdog_stale_hours === 4, "save re-read the newer file and kept the other edit");
  await s.ctx.close();

  console.log("4. trouble: Mac asleep, upload failed, watchdog open, a reel ready and one held");
  s = await scenario(browser, "trouble", {clock: DEC9, mutate: st => {
    dec9(st);
    st.files["status/tick.json"] = JSON.stringify({at: "2026-12-09T13:05:00Z", by: "tick", summary: "batch 3 scouting"});
    st.runs.unshift({id: 1, name: "batch 3: scout", path: ".github/workflows/render-check.yml", display_title: "batch 3: scout 0023-0028", status: "queued", conclusion: null, head_branch: "render/temples3", created_at: "2026-12-09T15:40:00Z", updated_at: "2026-12-09T15:40:00Z", html_url: "https://github.com/x"});
    st.runs.unshift({id: 2, name: "scheduled slot", path: ".github/workflows/produce.yml", display_title: "scheduled slot", status: "completed", conclusion: "failure", head_branch: "main", created_at: "2026-12-09T16:55:00Z", updated_at: "2026-12-09T16:57:00Z", run_started_at: "2026-12-09T16:55:05Z", html_url: "https://github.com/x/runs/2"});
    st.issues = [{number: 7, state: "open", title: "reelmaker needs attention", labels: [{name: "watchdog"}], html_url: "https://github.com/x/issues/7", body: "PROBLEMS:\n - 1 build(s) waiting over an hour for the Mac: it is probably off or asleep."}];
    for (const id of ["0023", "0024"]) { const p = Object.keys(st.files).find(k => k.startsWith("episodes/" + id)); st.files[p] = st.files[p].replace(/^status: draft/m, "status: ready"); }
    st.files["episodes/settings/0024.json"] = JSON.stringify({approved: false});
  }});
  await ready(s.page);
  await shot(s.page, "04-trouble-overview.png"); await s.page.screenshot({path: path.join(OUT, "04-trouble-full.png"), fullPage: true});
  check(/Needs attention/.test(await s.page.textContent("#pilltxt")), "pill says needs attention");
  check(await s.page.locator("#h-mac.bad").count() === 1, "Mac card red when a build waits > 1 h");
  await s.page.click('button[aria-label="Hold 0023"]'); await s.page.waitForTimeout(500);
  const hw = s.st.writes.find(x => x.path === "episodes/settings/0023.json");
  check(hw && JSON.parse(hw.text).approved === false, "hold writes approved:false");
  await s.page.click('button[aria-label="Hold 0024"]'); await s.page.waitForTimeout(500);
  const hr = s.st.writes.filter(x => x.path === "episodes/settings/0024.json").pop();
  check(hr && JSON.parse(hr.text).approved === true, "release writes approved:true");
  check(!s.st.writes.some(x => /^episodes\/\d{4}-.*\.yaml$/.test(x.path)), "never writes episode YAML");
  await shot(s.page, "s-queue-hold.png", "#queue");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("4b. key without Issues permission: alerts come from status/watchdog.json");
  s = await scenario(browser, "noissues", {clock: DEC9, mutate: st => { dec9(st); st.issuesForbidden = true;
    st.files["status/watchdog.json"] = JSON.stringify({ok: false, problems: ["1 build(s) waiting over an hour for the Mac: it is probably off or asleep."], issue: "https://github.com/x/issues/7"}); }});
  await ready(s.page);
  check(await s.page.locator("#h-dog.bad").count() === 1 && /waiting over an hour/.test(await s.page.textContent("#h-dog")), "watchdog alert shown from the status file");
  await shot(s.page, "s-watchdog-from-file.png", "#health");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("4c. library stats");
  s = await scenario(browser, "stats", {clock: DEC9, mutate: st => { dec9(st);
    const vids = Object.keys(st.files).filter(k => /^episodes\/uploads\/\d{4}\.json$/.test(k)).map((k, i) => {
      const id = k.slice(17, 21), y = JSON.parse(st.files[k]).youtube;
      return {episode: id, video: y.id, url: y.url, viewCount: String(1200 * (i + 1) + 37), likeCount: String(40 + i),
              analytics: {views: 1000 * (i + 1), averageViewPercentage: 55 + (i * 7) % 40, shares: 3 * i, subscribersGained: i % 5, subscribersLost: i % 2}}; });
    st.files["private/status/stats.json"] = JSON.stringify({at: "2026-12-09T02:23:00Z", has: {video_stats: true, analytics: true}, analytics_error: null, videos: vids}); }});
  await ready(s.page);
  check(/views/.test(await s.page.textContent("#lib")) && !(await s.page.locator("#libsort").isHidden()), "library shows stats and sort");
  await s.page.click('#libsort button[data-v="views"]');
  const firstViews = await s.page.locator("#lib a .stats b").first().textContent();
  check(/k$/.test(firstViews), "sorted by views, top shows " + firstViews);
  await s.page.click("#statsbtn"); await s.page.waitForTimeout(400);
  check(s.st.dispatched === "stats.yml", "Refresh stats dispatches stats.yml");
  await shot(s.page, "s-library-stats.png", "#library");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("4d. reports feed and NEEDS OWNER");
  s = await scenario(browser, "reports", {clock: DEC9, mutate: st => { dec9(st);
    for (const k of Object.keys(st.files)) if (k.startsWith("status/reports/")) delete st.files[k];
    st.files["status/reports/README.md"] = "# Reports\n- 2026-12-10 04:20Z · example line in the readme\n";
    st.files["status/reports/instagram.md"] = "# instagram\n- 2026-12-09 16:40Z · **NEEDS OWNER**: approve the Instagram app in Meta settings\n- 2026-12-09 12:10Z · first reel posted to Instagram\n";
    st.files["status/reports/dashboard.md"] = "# dashboard\n- 2026-12-09 17:00Z · control room live\n"; }});
  await ready(s.page);
  check(/approve the Instagram app/.test(await s.page.textContent("#needs")), "NEEDS OWNER shown at the top");
  check((await s.page.locator("#feed .r").count()) === 3 && !/readme/.test(await s.page.textContent("#feed")), "feed has 3 lines, README skipped");
  check(/control room live/.test(await s.page.locator("#feed .r").first().textContent()), "newest first");
  await shot(s.page, "s-reports.png", "main");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("4e. Mac verdict and usage");
  s = await scenario(browser, "mac", {clock: DEC9, mutate: st => { dec9(st);
    st.runs.unshift({id: 9, name: "batch 3", path: ".github/workflows/render-check.yml", display_title: "batch 3: build 0023-0028", status: "queued", conclusion: null, head_branch: "render/temples3", created_at: "2026-12-09T17:15:00Z", updated_at: "2026-12-09T17:15:00Z", html_url: "https://github.com/x"});
    st.runs.unshift({id: 8, name: "batch 2", path: ".github/workflows/render-check.yml", display_title: "batch 2: build 0031", status: "in_progress", conclusion: null, head_branch: "render/temples4", created_at: "2026-12-09T17:10:00Z", run_started_at: "2026-12-09T17:11:00Z", job_started_at: "2026-12-09T17:12:00Z", updated_at: "2026-12-09T17:11:00Z", html_url: "https://github.com/x"});
    st.tickCommits = [{commit: {committer: {date: "2026-12-09T16:05:00Z"}}}, {commit: {committer: {date: "2026-12-09T15:05:00Z"}}}]; }});
  await ready(s.page); await s.page.waitForTimeout(600);
  const v = await s.page.textContent("#maccard");
  check(/Wait ~/.test(v) && /After the queued one too/.test(v) && /loses it/.test(v), "Mac card says wait, with both ETAs");
  const use = await s.page.textContent("#usecard");
  check(/Your Mac/.test(use) && /GitHub servers/.test(use) && /2 ticks/.test(use), "usage shows Mac, GitHub, ticks");
  const pillT = await s.page.textContent("#macpill");
  check(/^Safe to close at \d\d:\d\d \(in \d+ min\)/.test(pillT), "top bar: " + pillT);
  check(/batch 2: build 0031/.test(await s.page.getAttribute("#macpill", "title")), "pill names the build on hover");
  await shot(s.page, "s-topbar-mac.png", "header");
  await s.page.click('#userange button[data-v="week"]');
  await shot(s.page, "s-mac-and-usage.png", "#mac");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("4f. on time, Instagram slots, ntfy, builder");
  s = await scenario(browser, "ontime", {clock: DEC9, mutate: st => { dec9(st);
    const c = JSON.parse(st.files["config/pipeline.json"]); Object.assign(c, {instagram_since: "2026-12-09T00:00:00Z", instagram_slots_ist: ["12:00", "18:30", "21:30"], instagram_delay_hours: 24, builder: "mac", ntfy_topic: "reelmaker-test123"});
    st.files["config/pipeline.json"] = JSON.stringify(c, null, 1);
    st.clockRuns = [
      {id: 31, status: "pending", created_at: "2026-12-09T17:17:00Z", updated_at: "2026-12-09T17:17:00Z", triggering_actor: {login: "owner"}},
      {id: 30, status: "in_progress", created_at: "2026-12-09T15:00:00Z", run_started_at: "2026-12-09T15:00:10Z", updated_at: "2026-12-09T15:00:10Z", triggering_actor: {login: "github-actions[bot]"}}]; }});
  await ready(s.page);
  const ot = await s.page.textContent("#ontime");
  check(/Clock loop running/.test(ot) && /last ping 3 min ago/.test(ot) && /Hourly tick/.test(ot) && /reelmaker-test123/.test(ot), "three layers and ntfy topic shown");
  check(/12:00/.test(await s.page.textContent("#igslots")), "Instagram slots shown");
  await s.page.click('#builder button[data-v="github"]');
  check(/build on GitHub/.test(await s.page.textContent("#diff")), "builder switch shows as unsaved change");
  await s.page.click("#save"); await s.page.waitForTimeout(500);
  const wb = s.st.writes.filter(x => x.path === "config/pipeline.json").pop();
  check(wb && JSON.parse(wb.text).builder === "github" && JSON.parse(wb.text).ntfy_topic === "reelmaker-test123", "builder saved, other keys kept");
  check(/Safe to close now/.test(await s.page.textContent("#macpill")), "Mac safe when building on GitHub");
  await shot(s.page, "s-ontime.png", "#ontime"); await shot(s.page, "s-controls-full.png", "#controls");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("4g. Instagram forecast");
  s = await scenario(browser, "instagram", {clock: "2026-12-11T05:00:00Z", mutate: st => {
    const c = JSON.parse(st.files["config/pipeline.json"]); Object.assign(c, {instagram_since: "2026-12-10T00:00:00Z", instagram_slots_ist: ["12:00", "18:30", "21:30"], instagram_delay_hours: 24});
    st.files["config/pipeline.json"] = JSON.stringify(c, null, 1);
    for (const k of Object.keys(st.files)) if (/^episodes\/uploads\//.test(k)) delete st.files[k];
    const up = (id, o) => st.files[`episodes/uploads/${id}.json`] = JSON.stringify(o);
    up("0023", {youtube: {id: "aaaaaaaaaaa", url: "https://youtube.com/shorts/aaaaaaaaaaa", at: 1796872040, publish_at: "2026-12-10T04:00:00Z"}, instagram: {id: "1", at: 1796876828, url: "https://www.instagram.com/reel/AAA/"}});
    up("0024", {youtube: {id: "bbbbbbbbbbb", url: "https://youtube.com/shorts/bbbbbbbbbbb", at: 1796872098, publish_at: "2026-12-10T05:15:00Z"}});
    up("0038", {youtube: {id: "ccccccccccc", url: "https://youtube.com/shorts/ccccccccccc", at: 1796872098, publish_at: "2026-12-10T02:30:00Z"}});
    up("0026", {youtube: {id: "ddddddddddd", url: "https://youtube.com/shorts/ddddddddddd", at: 1796872155, publish_at: "2026-12-11T02:30:00Z"}});
    st.files["private/status/stats.json"] = JSON.stringify({at: "2026-12-11T04:00:00Z", has: {video_stats: true, analytics: false}, videos: [
      {episode: "0024", published: "2026-12-10T05:15:00Z", viewCount: 700}, {episode: "0038", published: "2026-12-10T02:30:00Z", viewCount: 1300}, {episode: "0026", published: "2026-12-11T02:30:00Z", viewCount: 200}]}); }});
  await ready(s.page);
  const ig = await s.page.textContent("#igcard");
  check(/0038/.test(ig.split("posted")[0].slice(0, 400)) && /Next on Instagram/.test(ig), "next Instagram reel is the best views/h ready one (0038)");
  check(/0024/.test(ig) && /posted/.test(ig) && /0023/.test(ig), "lists the one after and the last posted");
  check(/12:00 0038/.test(await s.page.textContent("#tl")), "schedule shows the Instagram lane");
  const c1 = await s.page.textContent("#igcd"); await s.page.clock.runFor(2000); check(c1 !== await s.page.textContent("#igcd"), "Instagram countdown ticks");
  await shot(s.page, "s-instagram.png", ".hero"); await shot(s.page, "s-schedule.png", "#tlcard");
  check(await s.page.locator("#igcard.bad").count() === 0, "Instagram card calm when runs are fine");
  await s.ctx.close();
  s = await scenario(browser, "igfail", {clock: "2026-12-11T05:00:00Z", mutate: st => {
    st.igRuns = [{id: 5, status: "completed", conclusion: "failure", created_at: "2026-12-11T04:40:00Z", html_url: "https://github.com/x/runs/5"}]; }});
  await ready(s.page);
  check(await s.page.locator("#igcard.bad").count() === 1 && /posting run failed/.test(await s.page.textContent("#igcard")), "Instagram card red when the last post run failed");
  await shot(s.page, "s-instagram-failed.png", "#igcard");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("5. empty: nothing scheduled, nothing posted, no ledger");
  s = await scenario(browser, "empty", {mutate: st => {
    for (const k of Object.keys(st.files)) if (/^episodes\//.test(k)) delete st.files[k];
    st.files["episodes/published.json"] = "[]"; st.files["docs/14-continuous.md"] = "# nothing\n"; st.runs = []; st.branches = [{name: "main"}];
  }});
  await ready(s.page); await s.page.screenshot({path: path.join(OUT, "05-empty-full.png"), fullPage: true}); console.log("  shot 05-empty-full.png");
  check(s.errors.length === 0, "no page errors " + s.errors.join(" | "));
  await s.ctx.close();

  console.log("6. loading");
  s = await scenario(browser, "loading", {delay: 4000});
  await s.page.waitForTimeout(600); await s.page.screenshot({path: path.join(OUT, "06-loading.png")}); console.log("  shot 06-loading.png");
  await s.ctx.close();

  console.log("7. error: key refused");
  s = await scenario(browser, "error", {status: 401});
  await s.page.waitForTimeout(800); await s.page.screenshot({path: path.join(OUT, "07-key-refused.png")}); console.log("  shot 07-key-refused.png");
  check(/refused the key/.test(await s.page.textContent("#connecterr")), "explains the refused key");
  await s.ctx.close();

  console.log("8. first visit: connect screen");
  s = await scenario(browser, "connect", {token: ""});
  await s.page.waitForTimeout(400); await s.page.screenshot({path: path.join(OUT, "08-connect.png")}); console.log("  shot 08-connect.png");
  await s.ctx.close();

  console.log("9. phone");
  s = await scenario(browser, "phone", {clock: DEC9, mutate: dec9, viewport: {width: 390, height: 844}});
  await ready(s.page); await s.page.waitForTimeout(700);
  await s.page.screenshot({path: path.join(OUT, "09-phone-full.png"), fullPage: true}); console.log("  shot 09-phone-full.png");
  const sw = await s.page.evaluate(() => document.documentElement.scrollWidth);
  check(sw <= 390, "no sideways scroll on a phone (" + sw + "px)");
  await s.ctx.close();

  await browser.close();
  console.log(failures ? failures + " check(s) failed" : "all checks passed");
  process.exit(failures ? 1 : 0);
})();
