# Using someone else's Meta app/developer account to post Reels to Sayuri's Instagram

Researched 2026-10-29. Meta has moved its docs to `developers.facebook.com/documentation/...`, and older `/docs/` URLs still resolve. This was a short pass with few tool calls, so some points are inferred and are marked that way.

## 1. Can the colleague add Sayuri as Admin, Developer or Tester? Must she be a registered developer?

### Takeaway
Admin, Developer and Analytics roles require a Meta Developer account, so they are blocked for Sayuri. The **Tester** role can be given to a regular Facebook user with no developer registration. Meta also has an "Authorized App Tester" category, meaning any Facebook user who can log in and grant permissions while the app is in development.

### Cited Findings
- The roles are Administrator, Developer, Tester, Authorized App Tester and Analytics User. Administrator, Developer and Analytics require a Meta Developer Account. Tester invites can go to developers or regular users. Testers must be employees or people working under an agreement to act on the app owner's behalf. — [App Roles](https://developers.facebook.com/docs/development/build-and-test/app-roles)
- Testers can test login permissions, features and products, but cannot edit settings. — [App Roles](https://developers.facebook.com/docs/development/build-and-test/app-roles)

### Inferences
- Sayuri, as a Tester (or Authorized App Tester) on the colleague's app, can log in through the app's Facebook Login and grant permissions. That produces a user token for her own accounts without her ever registering as a developer.
- Sayuri needs only an ordinary Facebook account. If that account is itself restricted or unverified, this route could still fail.

### Gaps
- I did not confirm whether accepting a Tester invite (at developers.facebook.com/requests) triggers the same SMS verification that blocked her. Community reports on this point were not checked.

## 2. Can the colleague's app get a token for Sayuri's IG account (Tester login or Business portfolio sharing)? Which permissions and access level?

### Takeaway
Yes. Standard Access is enough when the app serves only accounts that people with a role on the app own or manage, and Standard Access needs no App Review. Advanced Access (App Review plus Business Verification) is needed only for accounts not owned or managed by people with a role on the app or its business portfolio.

### Cited Findings
- Standard Access is the default and is for people with roles on the app. Advanced Access is required to serve professional accounts you don't own or manage, and it needs App Review and Business Verification. — [Instagram Platform overview](https://developers.facebook.com/docs/instagram-platform/overview)
- Publishing works with an Instagram User token (Business Login for Instagram) or a Facebook Page token (Facebook Login). The permissions are `instagram_business_basic` + `instagram_business_content_publish`, or `instagram_basic` + `instagram_content_publish` (+ `pages_show_list`, `pages_read_engagement`) on the Facebook Login path. — [Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing)
- Short-lived tokens last 1 hour. Long-lived tokens last 60 days and can be refreshed. The publishing limit is 50 posts per 24 hours. The user needs MANAGE or CREATE_CONTENT tasks on the linked Page, and Page Publishing Authorization can block publishing. — [Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing)

### Inferences
- Simplest route: the colleague's app uses **Business Login for Instagram** and adds Sayuri's Instagram account as an Instagram Tester (App Dashboard → Roles → Instagram Testers; she accepts in the Instagram app or website under Apps and Websites). She then logs in, and the token is for her IG account. No Facebook Page is needed. This is based on how Business Login for Instagram worked in 2024–25 and was not re-verified here.
- Business portfolio route: Sayuri adds the colleague's business as a partner on her Instagram account and Page, or adds the colleague as a person with full or content control. The colleague can then authorize with their own Facebook Login, and the Page token covers her IG account. That counts as an account "managed by" a role holder, so Standard Access applies.
- Caveat: the token holder can then post to her account. She can revoke access anytime by removing the app or partner.

### Gaps
- The exact current UI labels for partner or asset sharing in Meta Business Suite (late 2026) were not verified.

## 3. Can a business portfolio system user token post to an IG account the business owns?

### Takeaway
Probably yes, and Sayuri would not need to be a developer. However, it needs a real-person admin on the portfolio, an app owned by or claimed into the same portfolio, and the IG account and Page assigned to the system user. The system-user docs say the permissions need App Review, which is heavier than the Tester route.

### Cited Findings
- Only an admin user or admin system user can create a system user. The app and the system user must belong to the same business, and the business must claim, create or share the app. — [System Users overview](https://developers.facebook.com/docs/business-management-apis/system-users/overview)
- Token generation needs Standard Access (or allow-listing), and the app must pass App Review (and Business Verification if applicable) for the needed permissions. Standard Access allows 1 system user plus 1 admin system user. — [System Users overview](https://developers.facebook.com/docs/business-management-apis/system-users/overview)

### Inferences
- If Sayuri's IG account sits in the colleague's (brand's) portfolio, a system user in that portfolio could hold a non-expiring token. She would have to move her account into, or share it with, the brand's portfolio.

### Gaps
- I did not confirm whether `instagram_content_publish` via a system user works without App Review in practice. Developer community reports are mixed and were not checked.

## 4. Concrete steps (recommended: Tester route)

### Takeaway
Have the colleague create the app and add Sayuri as a Tester. She accepts the invite, logs in once through the app, and the long-lived token goes into `ig_publish.py`.

### Cited Findings
- Roles, permissions and tokens are as cited above. — [App Roles](https://developers.facebook.com/docs/development/build-and-test/app-roles); [Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing)

### Inferences
1. Colleague: create a Business-type app and add the Instagram product (Business Login for Instagram, or Facebook Login for Business with `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`). Leave the app in development mode with Standard Access.
2. Colleague: under App Roles → Testers, add Sayuri's Facebook account (or under Instagram Testers, her IG handle smokingpenguin23).
3. Sayuri: accept the invite (Facebook: developers.facebook.com/requests; Instagram: Settings → Apps and websites → Tester invites).
4. Sayuri: run the login flow (Graph API Explorer under the colleague's app, or the app's OAuth URL) and grant the permissions. Exchange for a 60-day token and refresh it before it expires.
5. Make sure smokingpenguin23 is a professional account (and, on the Facebook Login path, linked to a Page she manages).
6. Fallback: the colleague manages her assets via a business portfolio partner share, or a system user if the account is in the brand's portfolio.

### Gaps
- Whether the Tester acceptance page forces SMS developer verification is untested. This is the key risk to check first.
