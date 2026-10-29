# Alternatives and support for Meta developer registration when SMS verification fails (as of Oct 2026)

Source caveat: almost all evidence comes from Meta Community Forums (communityforums.atmeta.com) user threads, many from Quest/Horizon developers whose registration flow differs from developers.facebook.com. No Stack Overflow or Reddit threads were found. Official docs describe phone + email only.

## Credit card, WhatsApp, voice and email alternatives

### Takeaway
Meta has historically offered credit-card verification as the alternative to phone verification. In 2026 users report it as hit-or-miss: sometimes it works, sometimes the link is broken. No WhatsApp or voice-call option was found. Email gets a code too, but it is not a substitute for the phone step.

### Cited Findings
- The official register page lists 4 steps (Get Started, accept terms, verify account, choose occupation). In step 3, a confirmation code is sent to the phone **and** email you provide. Credit card is not mentioned. — [Meta: Register as a developer](https://developers.facebook.com/docs/development/register/)
- A Meta developer blog post says developers verify by confirming a mobile phone **or adding a credit card**. This is an old post, so it may be outdated. — [developers.facebook.com blog post 386](https://developers.facebook.com/blog/post/386)
- One user got verified by entering a credit card after SMS never arrived. Another said the card "did not work at all". — [Forum: stuck at SMS verification](https://communityforums.atmeta.com/questions-and-discussions-26/stuck-at-sms-verification-no-code-received-for-facebook-developer-account-179187)
- In Apr 2026, a user (South Korean number) got "A temporary error has occurred" on SMS for days, and the credit-card verification link was broken. — [Forum, Apr 2026](https://communityforums.atmeta.com/discussions/Questions_Discussions/sms-verification-error---temporary-error-when-registering-meta-developer-account/1371165)
- One thread was titled "Meta not accepting any CC for verification" (Quest dev). — [Forum](https://communityforums.atmeta.com/discussions/dev-quest/issues-making-developer-account-meta-not-accepting-any-cc-for-verification/1105224)
- In 2026, users reported that adding a payment method in Meta Business Suite or Ads Manager let them bypass the SMS step. This is unverified (reported in search summaries of forum threads). — [Forum: unable to receive SMS code](https://communityforums.atmeta.com/discussions/Questions_Discussions/unable-to-receive-sms-verification-code-required-to-create-meta-for-developers-a/1374269); [Forum: unable to verify account](https://communityforums.atmeta.com/discussions/dev-general/unable-to-verify-account-for-meta-for-developers/1325806)

### Inferences
- The card option seems to appear only on the verify step, usually after SMS fails, and only for some users. A payment method already on the Facebook account (Ads Manager or Business Suite billing) is the most-reported 2026 bypass.

### Gaps
- I found no official current doc on when the card option appears. I also found no evidence of a WhatsApp or voice-call option.

## Accounts Center number / two-factor authentication

### Takeaway
This is the most-reported working fix. Remove the number in Accounts Center, then re-add it (or add a new one) via Personal details or Two-factor, confirm the code there, and then retry developer verification. Authenticator-app 2FA reportedly did not count; SMS 2FA did.

### Cited Findings
- Removing and re-adding the number under two-factor settings ("Add phone number" even if one exists) triggered a fresh code. A second user said "re-adding my phone number worked." — [Forum 179187](https://communityforums.atmeta.com/questions-and-discussions-26/stuck-at-sms-verification-no-code-received-for-facebook-developer-account-179187)
- Another fix: add a new number first in Facebook personal info, then enter that number on developers.facebook.com. One commenter noted this needs a second number. — [Forum 1325806](https://communityforums.atmeta.com/discussions/dev-general/unable-to-verify-account-for-meta-for-developers/1325806)
- One user got the error "You can only complete this action in Accounts Center" when entering a phone number on the developer site. — [Forum 1325806](https://communityforums.atmeta.com/discussions/dev-general/unable-to-verify-account-for-meta-for-developers/1325806)
- Authenticator-app 2FA did not satisfy verification. SMS-based 2FA was what worked for one user. — [Forum 179187](https://communityforums.atmeta.com/questions-and-discussions-26/stuck-at-sms-verification-no-code-received-for-facebook-developer-account-179187)
- In Feb 2026, re-adding the number was suggested; it "worked for me on one of my Meta accounts", but it was unconfirmed for developer registration, and the thread is unresolved. — [Forum, Jan–Feb 2026](https://communityforums.atmeta.com/discussions/Questions_Discussions/cant-complete-developer-registration---sms-code-not-received-after-device-not-re/1363217)

### Gaps
- No official confirmation exists that a number verified in Accounts Center skips the developer SMS step.

## New or young accounts, device trust, rate limits

### Takeaway
I found no official fixed waiting period for developer registration. Reported blocks come from unrecognized devices or networks and from rate limits. Users say these lift after roughly 24–72 hours of normal use on the same device. Repeated retries can trigger a restriction.

### Cited Findings
- WhatsApp Embedded Signup docs list a "too new" error: a new Facebook account can't create a business account; try again in about an hour. This applies to Business Manager, not developer registration. — [Meta: Embedded signup errors](https://developers.facebook.com/docs/whatsapp/embedded-signup/errors)
- "You can't make this change at the moment" was tied to an unrecognized device. Reportedly it lifted after 24–72 h of normal activity (anecdotal). — [Forum: can't create a developer account](https://communityforums.atmeta.com/discussions/WebXRDevelopment/cant-create-a-developer-account/1330148)
- In Jan 2026, the first SMS passed, then a "device not recognized" error appeared and no further codes arrived for days. The user said the number was not VoIP. — [Forum 1363217](https://communityforums.atmeta.com/discussions/Questions_Discussions/cant-complete-developer-registration---sms-code-not-received-after-device-not-re/1363217)
- Suggested tips: turn off VPN, try another browser or device, try the number format with and without a leading 0, wait 24–48 h (rate limiting). — [Forum 1371165](https://communityforums.atmeta.com/discussions/Questions_Discussions/sms-verification-error---temporary-error-when-registering-meta-developer-account/1371165)
- After repeated attempts, a warning to "slow down" appeared, risking an account restriction. — [Forum 1355870](https://communityforums.atmeta.com/discussions/Questions_Discussions/persistent-temporary-error-on-phone-verification-during-developer-registration/1355870)
- Meta acknowledged an "infinite phone verification loop" bug and says it is fixed; retry after the "About You" section. — [Meta investigation](https://developers.meta.com/horizon/feedback/developer-dashboard/investigations/1635015494626059/)

### Gaps
- I found no source stating a minimum account age for developer registration.

## Support channels

### Takeaway
There is no dedicated, reliable human channel for people who are not yet developers. The options, roughly in order: the developer support Contact form (needs sign-in, and can loop), Facebook Help Center "Report a problem", Meta Business Support / Meta AI business assistant (if there is an ad account), and community forums. Quest support explicitly can't help.

### Cited Findings
- A community manager advised signing in at the Developer Support Center and using Contact Us. Quest support said: "we do not have the tools and resources to assist with developer accounts." — [Forum 1330148](https://communityforums.atmeta.com/discussions/WebXRDevelopment/cant-create-a-developer-account/1330148)
- The Horizon developer support form (developers.meta.com/horizon/support) was suggested when SMS and card both fail. — [Forum 1371165](https://communityforums.atmeta.com/discussions/Questions_Discussions/sms-verification-error---temporary-error-when-registering-meta-developer-account/1371165)
- Logging in to the support portal can fail with "contact support", which creates a loop. — [Forum 1336354](https://communityforums.atmeta.com/discussions/dev-dashboard/cant-connect-to-meta-horizon-developer-support-portal/1336354)
- Some users were told to use the forums. Others reported problems via the Facebook Help Center. — [Forum 179187](https://communityforums.atmeta.com/questions-and-discussions-26/stuck-at-sms-verification-no-code-received-for-facebook-developer-account-179187); [Forum 1355870](https://communityforums.atmeta.com/discussions/Questions_Discussions/persistent-temporary-error-on-phone-verification-during-developer-registration/1355870)
- Live Ads Specialist chat via "Get Help" is mainly for advertisers. Personal-only users rarely see a chat option. A Meta AI business assistant is available in Ads Manager, Business Suite and Business Support Home (third-party guide). — [SocialPilot](https://www.socialpilot.co/facebook-marketing/how-to-contact-facebook); [SleekFlow](https://sleekflow.io/en-us/blog/facebook-support)
- Meta Verified reportedly includes priority live-chat support for account issues in some regions. The only source found was low quality; this is unconfirmed. — [dlink community page (low quality)](https://academycommunity.dlink.com/photos/instagram-logo-2022-svg-webp-29)

### Gaps
- I found no official page on whether Meta Verified chat agents handle developer registration.

## Business Suite / Business Manager / business verification

### Takeaway
Business verification is not a prerequisite for and not a substitute for developer registration. The relevant link is a payment method added via Business Suite or Ads Manager, which users report as a bypass of SMS.

### Cited Findings
- Payment method in Business Suite or Ads Manager let users skip SMS (two unverified 2026 reports). — [Forum 1374269](https://communityforums.atmeta.com/discussions/Questions_Discussions/unable-to-receive-sms-verification-code-required-to-create-meta-for-developers-a/1374269)

### Gaps
- I found no official statement linking business verification to developer registration.

## What users reported as the actual fix (2024–2026)
1. Remove and re-add the number (or add a new one) in Accounts Center using SMS 2FA, then retry. This is the most-confirmed fix. — [179187](https://communityforums.atmeta.com/questions-and-discussions-26/stuck-at-sms-verification-no-code-received-for-facebook-developer-account-179187), [1325806](https://communityforums.atmeta.com/discussions/dev-general/unable-to-verify-account-for-meta-for-developers/1325806)
2. Credit card on the verify step, or a payment method in Ads Manager or Business Suite. Results are mixed. — same threads; [1374269](https://communityforums.atmeta.com/discussions/Questions_Discussions/unable-to-receive-sms-verification-code-required-to-create-meta-for-developers-a/1374269)
3. Stop retrying; wait 24–72 h on the same device and network with no VPN; try another browser. — [1371165](https://communityforums.atmeta.com/discussions/Questions_Discussions/sms-verification-error---temporary-error-when-registering-meta-developer-account/1371165), [1330148](https://communityforums.atmeta.com/discussions/WebXRDevelopment/cant-create-a-developer-account/1330148)
4. Using someone else's number, then unlinking it, was also suggested. This is not recommended (the account is tied to that number). — [1325806](https://communityforums.atmeta.com/discussions/dev-general/unable-to-verify-account-for-meta-for-developers/1325806)
