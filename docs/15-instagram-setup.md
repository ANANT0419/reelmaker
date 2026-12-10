# Instagram setup (owner, about 15 minutes)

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
github.com/anant0419/reelmaker → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**:
- Name `IG_TOKEN`, value: the token you copied → **Add secret**.

That is all. The account id is looked up from the token automatically, and no Facebook app id/secret is needed.
Tell Claude "IG token added" and which @handle you connected.
