# Instagram setup (owner, about 15 minutes)

**Done Dec 10, 2026:** account @aporia3.14, Meta app `reelmaker`, business portfolio `Reelmaker`. What actually worked (Meta changed the screens): app use case *Manage messaging & content on Instagram* → **API setup with Unified login** → create a business portfolio → step 1 *Create new configuration* (system-user token, never expires) → add the account as Instagram Tester → step 2 *Generate token* (log in with Instagram). That token is a Facebook Graph token: variables `IG_API=https://graph.facebook.com/v24.0` and `IG_USER_ID=17841424768559116` are set. The steps below are the original plan, kept for reference.

Checked against Meta's developer docs on 10 Dec 2026. We use **"Instagram API with Instagram Login"**:
no Facebook Page needed. Meta changes these screens often; if a button has a different name, pick the closest one
and tell Claude what you saw.

Never paste the token into a chat. It goes only into GitHub (step 5).

## 1. Make the account professional (phone, 2 min)
Use the Instagram account the reels should go to (the separate one for reelmaker).
1. Instagram app → your profile → ☰ menu → **Settings and activity**.
2. **Account type and tools** → **Switch to professional account** → pick **Creator** → any category (e.g. "Education").
3. Make sure the account is **public** (Settings → Account privacy → Private account: off). Meta requires this.

## 2. Make a Meta developer app (laptop, 5 min)
1. Go to **developers.facebook.com** and log in with Facebook. The first time it asks you to register as a
   developer (confirm your phone/email); accept.
2. **My Apps** → **Create app**.
3. App name: `reelmaker`, contact email: yours → **Next**.
4. Use case: choose **Other** → **Next**. App type: **Business** → **Next** → **Create app** (it may ask for your Facebook password).

## 3. Add Instagram to the app (2 min)
1. In the app's dashboard, find **Instagram** in the product list → **Set up**.
2. Open **API setup with Instagram login** (left menu: Instagram → API setup with Instagram login).

## 4. Connect your Instagram account and make a token (3 min)
1. Under **Generate access tokens**, click **Add account** and log in with the reelmaker Instagram account → **Allow**.
2. Back on that page, next to the account, click **Generate token**. Log in again if asked, tick
   the boxes, and allow.
3. A long token appears. Click **Copy**. (It lasts 60 days; the pipeline renews it.)

You don't need to submit the app for review: posting to your own account works in development mode.
(If the test post says otherwise, Claude will tell you the next step.)

## 5. Put it in GitHub (2 min)
github.com/ANANT0419/reelmaker → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**:
- Name `IG_TOKEN`, value: the token you copied → **Add secret**.

That is all. The account id is looked up from the token automatically, and no Facebook app id/secret is needed.
Tell Claude "IG token added" and which @handle you connected.

## 6. Optional: let the token renew itself (3 min)
Without this, the hourly health check opens a GitHub issue 10 days before the token runs out, and you repeat
steps 4-5. With it, the token renews on the 1st of each month by itself.
1. github.com → your photo → **Settings** → **Developer settings** → **Personal access tokens** →
   **Fine-grained tokens** → **Generate new token**.
2. Name `reelmaker secrets`, Expiration: 1 year, Repository access: **Only select repositories** → `reelmaker`.
3. Permissions → Repository permissions → **Secrets: Read and write** (nothing else) → **Generate token** → copy.
4. Add it as repository secret `SECRETS_PAT` (same place as step 5).

## How it runs (for Claude)
- `.github/workflows/instagram.yml` every 15 min: posts a reel when its YouTube public slot has passed
  (`reelmaker/instagram.py`), at most one per run and never two within 60 min. Test one by hand: Actions →
  instagram → Run workflow → episode id.
- Which reels: platforms include `instagram` (default since Dec 10, `posting.DEFAULTS`) and public time on/after
  `instagram_since` in `config/pipeline.json` (2026-12-10). Set it to `null` to switch Instagram off.
- The master (full video) is kept until Instagram has posted too (`reelmaker/cleanup.py`).
- Caption: `upload.ig_caption`: the episode text, a short photo-credits line (authors + licence), 3 hashtags.
- Token: `instagram-token.yml` monthly; `status/ig_token.json` holds only the date (and a hash prefix).
- How the video gets there (Dec 28): Instagram fetches it from the public master release. Sending the bytes ourselves
  is only the fallback: it fails about 35 s in on longer reels. To test reels without posting: run instagram-check
  with their ids.
