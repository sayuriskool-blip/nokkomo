# Instagram posting: one-time setup

> **Optional, not in use.** Right now Claude posts on instagram.com with Claude in Chrome (`config.json` → `posting: "web"`; steps in `.claude/skills/noki-publish/SKILL.md`). This guide is only for switching to Meta's API (`posting: "api"`), which needs a Meta developer account; registration failed on 2026-10-25 (`docs/decisions.md`).

This lets the Noki workflow post finished videos as Reels on **@smokingpenguin23** with **@nokkomomints** as collaborator, using Meta's official API (no browser automation, no passwords stored anywhere).

You do this once (about 45 minutes). After that, Claude posts for you, and every ~50 days you renew the access key (step 8, about 2 minutes).

**The one rule:** the access token and the app secret are like passwords. Paste them **only** into the file in step 5. Never into a chat (not even with Claude), an email, a screenshot, or a OneDrive file.

Meta changes its menu names now and then. If a button is called something slightly different, pick the closest match.

---

## 1. Make @smokingpenguin23 a Professional account

In the Instagram app, logged in as smokingpenguin23:

1. Profile → ☰ menu → **Settings and activity** → **Account type and tools** → **Switch to professional account**.
2. Pick any category (e.g. "Digital creator" or "Brand").
3. When asked **Creator or Business**, choose **Business**. Meta's docs say posting through the API works for both, but Business is the safest choice for this setup.

If it already says "Switch to personal account" there, it's already professional. Skip ahead.

## 2. Connect the account to a Facebook Page

This setup posts through Facebook's side of Meta, so the Instagram account has to be linked to a Facebook Page that **you manage with full control**.

1. On Facebook (your own Facebook account), create a Page if you don't have one for this: Menu → **Pages** → **Create new Page**. A simple name like "Noki" is fine; it doesn't have to be public-facing.
2. Link it: in the Instagram app, **Edit profile** → **Page** (under "Public business information") → **Connect existing Page** → pick the Page.
   (Or from the Page on Facebook: **Settings** → **Linked accounts** → **Instagram** → **Connect account**.)

## 3. Create the Meta developer app

1. Go to <https://developers.facebook.com> and click **Get started** / **Log in** with the same Facebook account. Accept the developer terms if it's your first time.
2. **My Apps** → **Create App**.
3. Use case: **Other** → **Next**. App type: **Business** → **Next**.
4. App name: `Noki Publisher` (anything works). Contact email: yours. **Create app**.
5. In the app dashboard, find **Instagram** in the product list → **Set up** → choose **API setup with Facebook login**.
   (Not "API setup with Instagram login". One app can use only one of the two.)
6. You created the app, so you're already its **Administrator** (check under **App roles** → **Roles**). That gives the app **Standard Access** to accounts you own or manage. You do **not** need App Review, Business Verification, or to "publish" the app.

## 4. Get an access token

1. Open the **Graph API Explorer**: <https://developers.facebook.com/tools/explorer>.
2. On the right: **Meta App** = your `Noki Publisher` app. **User or Page** = **User Token**.
3. Under **Permissions**, add these four:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`
   - `pages_show_list`
4. Click **Generate Access Token**. A Facebook window opens. Choose your Page and the smokingpenguin23 account, and allow everything it asks.
5. **Make it long-lived.** The token in the box only lasts about an hour.
   1. Click the small **ⓘ** next to it → **Open in Access Token Tool**.
   2. Click **Extend Access Token** at the bottom.
   3. Copy the **new** long token it shows. It lasts about 60 days.
6. Keep that tab open; you paste the token in the next step.

**Optional, but makes renewing a one-command job:** in your app dashboard open **App settings** → **Basic**. Note the **App ID**, and click **Show** next to **App secret** (Facebook asks for your password). You'll put both in the file below.

## 5. Create the credentials file

The file lives in your Windows user folder, **not** in OneDrive, so it never syncs anywhere.

1. Open **Git Bash** and run:
   ```bash
   mkdir -p "$USERPROFILE/.nokkomo" && notepad "$USERPROFILE/.nokkomo/instagram.env"
   ```
   Notepad asks to create the file: click **Yes**.
2. Type this in, then paste your long token after `IG_ACCESS_TOKEN=`:
   ```
   IG_LOGIN=facebook
   IG_ACCESS_TOKEN=paste-the-long-token-here
   IG_USER_ID=
   # optional: lets the script renew the token for you (step 8)
   FB_APP_ID=
   FB_APP_SECRET=
   ```
   Leave `IG_USER_ID` empty for now; the next step finds it.
3. Save and close. The file must be called exactly `instagram.env`, not `instagram.env.txt`.

Claude never needs to see this file. The posting script reads it itself and never prints the token or secret (they show up as `EAAx...wxyz`).

## 6. Check that everything works

In Git Bash, from the Nokkomo folder (in File Explorer, right-click the `Nokkomo` folder → **Open Git Bash here**):

```bash
source workflow/scripts/env.sh
"$WF_PY" workflow/scripts/ig_publish.py --verify-only --expect-username smokingpenguin23
```

(If it says `$WF_PY` is missing, run `bash workflow/scripts/bootstrap.sh` once first.)

**The first time**, `IG_USER_ID` is empty, so the check lists your Pages:

```
Page 'Noki' (Page id 1234...): Instagram @smokingpenguin23 -> IG_USER_ID=17841...
TO FIX: IG_USER_ID is not set: add IG_USER_ID=17841... to C:\Users\...\.nokkomo\instagram.env
```

Copy that number into the file after `IG_USER_ID=`. It's not secret. Save, and run the same command again.

**Success looks like this.** The last lines say:

```
permissions granted: instagram_basic, instagram_content_publish, pages_read_engagement, pages_show_list ...
account OK: @smokingpenguin23 (IG_USER_ID 17841...), matches --expect-username
publishing limit: 0 of 50 used in the last 24 h
verify-only: everything checked OK
```

Then `echo $?` prints `0`. This check only reads; it never posts anything.

**If it says…**

| Message | What to do |
|---|---|
| `missing required permission(s) ...` | Redo step 4 with all four permissions ticked, then paste the new token into the file. |
| `the token sees no Pages` / no Instagram account listed | Redo step 2: the Instagram account must be connected to a Page you manage. If your Page sits inside a Meta Business portfolio, add `business_management` and `ads_read` in step 4 too. |
| `the token's Instagram account is @..., not @smokingpenguin23` | Wrong account. Nothing was posted. Regenerate the token while choosing smokingpenguin23. |
| `code 190` / `invalid or expired` | The token ran out. Redo step 4 (or step 8 if it hasn't expired yet). |

## 7. First real test post

First a dry run. It prints exactly what would be sent and sends nothing:

```bash
"$WF_PY" workflow/scripts/ig_publish.py videos/noki-shorts/7-the-gym/renders/7-the-gym.mp4 \
  --expect-username smokingpenguin23 --collaborator nokkomomints --dry-run
```

Then the real post. **This publishes a public Reel**, so use a video you're happy to have up:

```bash
"$WF_PY" workflow/scripts/ig_publish.py videos/noki-shorts/7-the-gym/renders/7-the-gym.mp4 \
  --expect-username smokingpenguin23 --collaborator nokkomomints --result-json first-post.json
echo "exit code: $?"
```

It takes about a minute (upload, Instagram processing, publish), then prints the Reel's link.

**What the exit code means:**

- **0**: Posted, all good. The link is in the output.
- **1**: Did **not** post. The message says why; fix it and run again.
- **2**: Did **not** post and nothing was sent: a problem with the video file or the settings (wrong file type, missing `IG_USER_ID`, ...).
- **3**: It **is posted**, but something needs a look, e.g. the @nokkomomints collaborator couldn't be confirmed. **Do not run it again**; that would post a second copy. Open the Reel in Instagram. If @nokkomomints isn't on it, invite them by hand: **⋯** → **Edit** → **Tag people** → **Invite collaborator**.
- **4**: Not sure whether it posted (the connection dropped right at the publish step). **Do not run it again.** Check the profile in Instagram first. Only if the Reel still isn't there after a few minutes is it safe to try again.

**After the post:** @nokkomomints gets a collaborator invite and has to **accept it in their Instagram app**. Until then, the Reel shows only on smokingpenguin23.

**Also check from another account** (or logged out) that the Reel is visible to everyone. If it isn't, tell Claude: the app may need to be switched to Live mode.

From now on Claude runs this for you as part of the workflow (`/noki-auto` or `/noki-approve`). You only do it by hand this first time.

## 8. Renewing the token (every ~50 days)

The token from step 4 lasts about **60 days**, and an expired token can't be renewed (you'd have to redo step 4). Put a reminder in your calendar for about 50 days after you set this up.

**Easy way** (needs `FB_APP_ID` and `FB_APP_SECRET` in the file):

```bash
source workflow/scripts/env.sh
"$WF_PY" workflow/scripts/ig_publish.py --refresh-token --expect-username smokingpenguin23
```

It gets a fresh 60-day token and writes it into `instagram.env`. The old file is kept as `instagram.env.bak`, and the script checks that the new token works. It also saves the expiry date, so `--verify-only` (and every post) warns you when fewer than 10 days are left.

**By hand:** redo step 4 (Generate → Extend) and paste the new token over the old one in the file.

**Optional (a token that doesn't expire):**

1. In the Graph API Explorer, with your long-lived token in the box, run `me/accounts?fields=name,access_token`.
2. The `access_token` next to your Page is a **Page token**. Meta says a Page token fetched with a long-lived user token has no expiry date. Paste it into the file as `IG_ACCESS_TOKEN`.

With a Page token, `--verify-only` says it "could not list the token's permissions"; that's normal. If posting with it fails, go back to the user token.

## No developer account yet?

Both API routes (Facebook login and Instagram login) need a Meta developer account. Without one, Claude posts on instagram.com in Chrome instead (`posting: "web"`, the current setup). If that isn't possible either (`posting: "phone"`, or Chrome isn't signed in), the workflow makes, checks and delivers every video, then stops with status `checked` ("ready to post from phone") and gives you this checklist:

1. Save the video to your phone from the conversation (or from `Noki videos/Not posted yet/`).
2. Instagram app, signed in as **smokingpenguin23** → **+** → **Reel** → pick the video → **Next**.
3. **Tag people → Invite collaborator → nokkomomints**.
4. Paste the hashtag caption Claude gives you (the run's `post_caption`) → **Share**.
5. Send Claude the Reel's link so the run and `ideas/history.md` get marked "posted".

Once developer registration works (the SMS code often arrives a day later, or after you add and verify the phone in Facebook's Accounts Center), pick up again at step 3 above.

## Fallback: the "Instagram login" variant

Only if the Facebook route above is impossible (e.g. no Facebook account).

1. Make a **separate** app: Business type, **Instagram** → **API setup with Instagram login**.
2. Under **Generate access tokens**, add smokingpenguin23 and click **Generate token**. That gives a 60-day token. Its permissions are `instagram_business_basic` and `instagram_business_content_publish`.
3. In `instagram.env`, set `IG_LOGIN=instagram` and the new token. Run `--verify-only`; it prints the `IG_USER_ID` to add.
4. To renew later, run `--refresh-token`. This variant needs no app secret, but the token must be at least a day old and still valid.

Limits of this variant, according to Meta's docs:

- **Uploading the video file from this PC is officially Facebook-login-only.** If Meta refuses it, the video has to be at a public web link, passed with `--video-url https://...`.
- **Collaborator tags are officially Facebook-login-only.** The post may go up without @nokkomomints. The script then exits with code **3**, and you invite them by hand.

## Where this comes from (Meta's docs)

- Content publishing: <https://developers.facebook.com/docs/instagram-platform/content-publishing/>
- Uploading local videos (resumable upload): <https://developers.facebook.com/documentation/instagram-platform/content-publishing/resumable-uploads>
- Reel container parameters and video limits: <https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media>
- Instagram API with Facebook Login (Business and Creator accounts): <https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login>
- Getting started with Facebook Login (Pages, `instagram_business_account`): <https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/get-started>
- Facebook Login for Business permissions: <https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/business-login-for-instagram>
- Creating the app: <https://developers.facebook.com/documentation/instagram-platform/create-an-instagram-app>
- App Review (not needed for your own account): <https://developers.facebook.com/documentation/instagram-platform/app-review>
- Long-lived tokens: <https://developers.facebook.com/documentation/facebook-login/guides/access-tokens/get-long-lived>
- Collaborators read-back: <https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-media/collaborators>
- Publishing limit: <https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit>
- Instagram-login variant: <https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/business-login>
- Graph API Explorer: <https://developers.facebook.com/tools/explorer> · Access Token Tool: <https://developers.facebook.com/tools/debug/accesstoken>
