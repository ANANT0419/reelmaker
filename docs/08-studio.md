# Studio: the phone dashboard

`studio/index.html` is a single web page that drives the pipeline from a phone, with no terminal. It talks straight to the GitHub API from your browser, using a key that lives only on your device.

## What it does
| Tab | What you can do |
|---|---|
| **Queue** | Every episode: title, estimated length, state (draft / held / scheduled / due), the review contact sheet and one frame per shot, and the claims with their sources. **Publishing settings:** approve, YouTube and/or Instagram, privacy, publish date and slot (IST), and title, caption and hashtags. **Make review** renders a review (about 20 min). **Post now** renders and posts immediately. |
| **Request** | Ask for one reel on a topic, or N reels in a niche. Saved to `topics/requests.yaml` for the weekly scripting session. |
| **History** | What was posted, with links. |
| **Activity** | The latest render and post runs, with their status and a link to the GitHub log. |

## How it maps to the pipeline
- Settings are saved to `episodes/settings/<id>.json`. The episode YAML, which the writing session owns, is never rewritten by the page.
- **Posting slots:** `produce.yml` runs at 08:03, 10:03, … 22:03 IST. A cheap check (no installs) asks `python -m reelmaker.posting next` whether anything is due. **Due** means:
  - `status: ready`
  - approved
  - at least one platform ticked
  - publish time passed (or none set)
  - not already published

  Only then does it render and post. Expect the post about 20 minutes after the slot.
- **Nothing posts without approval.** A ready episode with no settings file is *held*.
- **Make review** runs `render-check.yml` for that one episode on `main`. Its contact sheets are committed to `review/<id>/`.
- **Post now** runs `produce.yml` with that episode and upload on, using the saved platforms and privacy. It ignores the approval and the publish time; the confirm dialog shows what will happen.
- Title, caption and hashtag edits override the generated upload text at upload time (`reelmaker/upload.py`).

## One-time setup (about 10 minutes)
1. **Host the page (free).** GitHub Pages on a private repo needs a paid plan, so the page lives in its own small *public* repo. It contains no secrets and no repo names; you type those into the page.
   - On github.com, create a new **public** repo, e.g. `reelmaker-studio`, and add `index.html` (a copy of `studio/index.html`).
   - Repo → Settings → Pages → Source: *Deploy from a branch*, `main`, `/ (root)`.
   - The page appears at `https://<your-username>.github.io/reelmaker-studio/`. Add it to your phone's home screen.
2. **Make a key.** github.com → Settings → Developer settings → **Fine-grained tokens** → Generate:
   - Repository access: **Only select repositories** → this repo
   - Permissions: **Contents: Read and write**, **Actions: Read and write** (Metadata read-only is added automatically)
   - Expiration: 90 days. When it expires, the page says so; make a new one.
3. Open the page → ⚙︎ → enter `owner/repo` and paste the key → Connect.

## Safety
- The key is kept in this browser's storage only, and the page only ever sends it to `api.github.com`. A content policy in the page blocks every other host. The one library it loads (js-yaml, from cdnjs) is pinned with an integrity hash, so a tampered copy won't run.
- The key can only touch this one repo: it can change files and start workflows, nothing else. If your phone is lost, revoke it on GitHub (Settings → Developer settings → Fine-grained tokens).
- Never paste the key into chat or commit it.
- "Forget key on this device" (⚙︎) removes it from the browser.

## Cost (GitHub Actions free minutes, private repo: 2,000/month)
- Slot checks: 8 a day, about 1 billed minute each ≈ 240 min/month.
- Each render or post: about 15–25 min.

That leaves room for about 70–90 reels a month. Making the repo public would make Actions minutes unlimited.
