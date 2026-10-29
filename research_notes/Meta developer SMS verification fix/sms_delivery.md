# Meta for Developers registration: SMS code never arrives (US, iPhone)

## Which short codes/sender IDs does Meta use in the US, can carriers block them, and how do you unblock?

### Takeaway
Facebook's long-standing US SMS short code is 32665 ("FBOOK"). Carrier short-code blocks, especially T-Mobile line-level blocks, are a documented cause, and the carrier can lift them. No official Meta or carrier page lists the codes Meta currently uses.

### Cited Findings
- 32665 = FBOOK, Facebook's notification and text short code (older Dummies guide; texting "stop" to it ended Facebook texts) — [Dummies](https://www.dummies.com/social-media/facebook/use-facebook-texts/)
- Verizon community thread: a user on iPhone could not receive 32665 texts needed for Facebook login. The "solution" was only a generic pointer to Verizon support tools — [Verizon Community](https://community.verizon.com/t5/Apple/Cannot-receive-Facebook-32665-short-code-sms/td-p/1815829)
- Verizon thread: a Verizon "premium SMS" block should NOT stop codes like Facebook's, which are classed as standard/enhanced, not premium, messages — [Verizon Community](https://community.verizon.com/t5/Verizon-Messages/4-DIGIT-5-DIGIT-NUMBERS-HELP/td-p/6296)
- T-Mobile moderator: the most common cause of missing verification texts is a blocking feature on the specific line, which support can remove. T-Mobile can also blacklist or whitelist individual short codes — [T-Mobile Community](https://www.t-mobile.com/community/discussions/accounts-services/verification-text/5749/replies/5759); [T-Mobile Community](https://es.t-mobile.com/community/discussions/accounts-services/not-receiving-verification-texts---not-using-digits/5076/replies/5091)
- Users found the sender sitting in their phone's Blocked Contacts after mass-blocking spam texts — [T-Mobile Community](https://www.t-mobile.com/community/discussions/accounts-services/why-am-i-randomly-not-receiving-texts/5200/replies/5248)
- Asking the carrier whether short-code messaging was blocked, and having it unblocked, fixed missing 2-step texts — [Samsung Community](https://us.community.samsung.com:443/t5/Galaxy-Note-Phones/Note-20-Ultra-not-receiving-automated-texts-2-step-verification/td-p/1529467)
- A Verizon user on a recycled number received 32665 texts from a previous owner's Facebook account, so a number's history with 32665 can matter — [Verizon Community](https://community.verizon.com/discussion/1146148/masked-numbers)

### Inferences
- If the number ever texted STOP to 32665, or the number was recycled from someone who did, the short code may be opted out for that number. Texting START (or "ON"/"fb") to 32665 is the standard short-code re-opt-in; this is unverified for Meta specifically.
- Concrete fix: call the carrier (or use chat) and ask, "Is short-code / third-party SMS blocked on my line? Please allow short code 32665." On T-Mobile, also check Scam Shield and family-control blocks. Note that Meta may send OTPs from other codes or long numbers too.

### Gaps
- No official 2024–2026 list of Meta's US OTP senders. MVNO-specific (Mint, Visible, Google Fi) short-code policies weren't found. Search results on 32665 were dominated by SEO spam on government subdomains, which were excluded.

## iPhone settings that hide codes

### Takeaway
On iOS 26, Screen Unknown Senders, the Transactions/Promotions/Junk filters, blocked contacts and Focus can all hide a code.

### Cited Findings
- iOS 26 "Screen Unknown Senders" (off by default) routes unknown senders to an Unknown Senders area. With notifications on, they show for 8 hours and then move there. Messages also sorts unknown SMS/RCS into Transactions and Promotions (Messages > Filter menu, top right) — [Apple Support](https://support.apple.com/en-gb/125068)
- Third-party SMS filter apps (Settings > Apps > Messages > Unknown & Spam) can access and file away unknown-sender messages — [Apple privacy](https://apple.com/legal/privacy/data/en/sms-filtering)
- Codes can go unnoticed if Time Sensitive notifications aren't allowed (third-party guide) — [Intulse](https://support.intulse.com/articles/iphone-call-filtering-settings)
- Anecdotal fix: toggle Filter Unknown Senders on, then off — [droidwin](https://droidwin.com/?p=40497)
- Do Not Disturb, Focus and spam filters can hide the message (generic guide, low quality) — [technobezz search result](https://www.technobezz.com/how-to-fix-facebook-not-sending-a-code-to-your-phone)

### Inferences
- Check: Messages > Filters (Unknown Senders, Transactions, Junk/Spam, Recently Deleted); Settings > Apps > Phone > Blocked Contacts (look for 32665 or 5–6 digit numbers); disable third-party filter apps; turn off Focus. Short codes are SMS-only, so iMessage being on or off shouldn't matter, but "Send as SMS"/RCS settings don't affect receiving.

### Gaps
- No source confirms that Meta codes specifically land in Transactions.

## VoIP, Google Voice, prepaid, ported numbers

### Takeaway
VoIP numbers usually fail because they can't receive short codes. Newly ported or swapped SIMs may have temporary 2FA holds.

### Cited Findings
- Google Voice and similar services don't support the short-code texting Facebook uses (dated, ~2012) — [TwisterMC](https://www.twistermc.com/36967/verify-facebook-account-google-voice-pinger)
- Facebook and Instagram are among the sites reported to reject virtual numbers; some sites accept only PSTN numbers — [Cloaked Help](https://help.cloaked.app/hc/en-us/articles/20373440034708)
- A business reported Facebook verification failing with Tello and Google Voice — [Meta Dev Community](https://developers.facebook.com/community/threads/710063984294193/)
- Some carriers hold 2FA/short-code texts for a few days after a SIM change or port as anti-SIM-swap fraud; users said texts resumed within 7 days (Canadian carrier) — [Public Mobile](https://productioncommunity.publicmobile.ca/t5/Get-Support/Facebook-SMS-problem/m-p/137411)

### Gaps
- No official Meta statement on VoIP or prepaid policy for developer registration.

## Rate limits after resends

### Takeaway
Repeated resends trigger "too many codes" or "slow down" blocks. Users waited 24+ hours. No official duration is published.

### Cited Findings
- Meta dev forum (Japan): after several attempts, a rate-limit warning; the user waited 24+ hours between tries with no success — [Meta Community Forums](https://communityforums.atmeta.com/discussions/Questions_Discussions/unable-to-receive-sms-verification-code-required-to-create-meta-for-developers-a/1374269)
- Quest dev thread: "requested too many codes" although none were received — [Meta Community Forums](https://communityforums.atmeta.com/discussions/dev-quest/developer-mode-authentication/1031446)
- Verizon user got a "too many codes, try back later" error for Facebook — [Verizon Community](https://community.verizon.com/discussion/1057629/facebook-sms-text-verification-code-not-being-recieved-locked-out)

### Inferences
- Stop resending; wait at least 24 hours, then try once.

## VPNs, ad-blockers, privacy browsers

### Takeaway
I found no specific sourced evidence. Users in threads tried multiple browsers and networks without success, which suggests the browser is rarely the cause. A "temporary error has occurred" message on submit is a separate, server-side failure.

### Cited Findings
- A user tried multiple browsers and networks with no change — [Meta Community Forums](https://communityforums.atmeta.com/discussions/Questions_Discussions/unable-to-receive-sms-verification-code-required-to-create-meta-for-developers-a/1374269)

### Gaps
- No source ties VPNs or ad-blockers to SMS non-delivery. Turning them off is still a cheap thing to try.

## What actually worked (2024–2026)

### Takeaway
The two most-reported workarounds bypass SMS entirely: add a payment method (Ads Manager billing or a credit card) to the Facebook account, or first add the phone number to the personal Facebook profile or Accounts Center. Meta staff rarely answer these threads.

### Cited Findings
- June 2025: adding a payment method in Ads Manager billing settings "successfully skipped" the developer verification step (3 reactions) — [Meta Community Forums](https://communityforums.atmeta.com/discussions/dev-general/unable-to-verify-account-for-meta-for-developers/1325806)
- June 2025: adding a second phone number to the personal Facebook profile first, then using it for developer verification, solved it for one user — same thread
- Same thread: the in-flow "verify with credit card" link was broken (June 2025)
- April 2024 (France): the account was verified as a developer by entering a credit card number instead of the SMS — [Meta Community Forums](https://communityforums.atmeta.com/discussions/dev-general/developer-account---sms-verification-issue/1185822)
- The credit-card verification option dates from 2010, and Facebook said the card isn't charged — [Facebook dev blog](https://developers.facebook.com/blog/post/386)
- Official docs only say that a code is sent to phone and email, with no troubleshooting or alternatives — [Register as a Meta Developer](https://developers.facebook.com/docs/development/register/)
- Counter-report: re-adding the number to Accounts Center 2FA (SMS) and trying the WhatsApp path both failed for one user (late 2025) — [Meta Community Forums](https://communityforums.atmeta.com/discussions/Questions_Discussions/unable-to-receive-sms-verification-code-required-to-create-meta-for-developers-a/1374269)

### Inferences
- Many reports involve numbers that receive every other service's SMS, so a large share of failures likely sit on Meta's side and phone-side fixes won't always help. The payment-method bypass is the highest-yield step.

### Gaps
- No Reddit or Stack Overflow 2026 threads were retrieved. The Meta forum thread 179187 returned a 404.
