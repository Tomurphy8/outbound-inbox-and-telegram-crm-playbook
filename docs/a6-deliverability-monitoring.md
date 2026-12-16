# A6. Deliverability monitoring

A fleet that was healthy last month can slide into spam this week. A DKIM record gets deleted in a DNS cleanup, a list with stale addresses bounces, a domain lands on a blocklist. This doc sets the daily and weekly checks, the numbers that stop sending, and what to do when a domain goes bad.

## The routine

| When | Check | Tool | Pass |
|---|---|---|---|
| Daily, early morning | DKIM, SPF, DMARC, MX present on every domain | `reference/dkim_watch.py`, `reference/health_check.sh` | All present, DKIM key unchanged |
| Daily | Blocklists: Spamhaus DBL and SURBL | `reference/health_check.sh` | Not listed |
| Daily | Bounce and unsubscribe rates per campaign (7-day window) | Sequencer stats | Under the kill-switch lines below |
| Daily | Warmup spam count and reputation per mailbox | Sequencer warmup stats | 0 spam, score 95%+ |
| Daily | Seed placement per domain | Placement service or own seeds ([A4](a4-warmup.md)) | 85%+ primary inbox over 14 days |
| Weekly (Monday) | Reply rate per domain against the fleet | Placement gauge (below) | No domain flagged |
| Weekly | Google Postmaster Tools per domain | postmaster.google.com | Spam rate under 0.1% |
| Weekly | Microsoft SNDS (if you send from your own IPs) | sendersupport.olc.protection.outlook.com/snds | Green |
| Monthly | Domain renewals, spare domain count, retired domains | Fleet sheet | 1 spare per 4 live domains |

Automate the daily checks with cron on a small server and send the results to Telegram or Slack (see [C1](c1-automation-and-agents.md)). A check that only runs when someone remembers does not run.

## DKIM watch

DKIM breaks quietly. The mail still sends; it just fails authentication and lands in spam. Common causes: a DNS host migration that drops TXT records, a key rotation in the admin console without a DNS update, or a reseller that re-provisions the domain.

`reference/dkim_watch.py` checks each domain's DKIM record every morning:

1. Looks up `<selector>._domainkey.<domain>` (selector `google` for Google, `selector1` and `selector2` for Microsoft).
2. Confirms `v=DKIM1` and a non-empty `p=` key, and estimates the key length.
3. Compares a fingerprint of the key with the one stored yesterday.
4. On a missing, empty or changed key, puts the domain on a hold list (cold sends 1 a day or 0) and sends an alert.
5. When the key is back and stable, releases the hold and sends one "fixed" note.

```bash
# Dry run: prints results and the alert it would send
python3 reference/dkim_watch.py --domains getacme.com,tryacme.com,acmehq.com

# Live: writes state and sends alerts
python3 reference/dkim_watch.py --domains-file ~/.config/outbound-playbook/domains.txt --apply
```

## Blocklists

Two lists matter most for sending domains:

| List | What it lists | Lookup | Listed answer | Refused answer |
|---|---|---|---|---|
| Spamhaus DBL | Domains seen in spam | `dig +short getacme.com.dbl.spamhaus.org` | `127.0.1.x` (x gives the reason: 2 spam, 4 phishing, 5 malware, 6 botnet C&C, 102 to 106 abused-legit variants) | `127.255.255.252`, `.254` or `.255`: your resolver was refused |
| SURBL multi | Domains seen in message bodies and abuse reports | `dig +short getacme.com.multi.surbl.org` | `127.0.0.x` with x other than 1 (a bitmask; 64 means the abuse list) | `127.0.0.1`: the query was blocked |

No answer (empty output) means not listed.

The refused answers matter. Spamhaus and SURBL block queries that come through large public resolvers (Google `8.8.8.8`, Cloudflare `1.1.1.1`, many cloud default resolvers). A refused query returns a code that a naive script reads as "listed", or worse, a script that only checks for empty output reads every domain as clean. Fix:

1. Run your own recursive resolver on the monitoring server (for example `unbound`), or
2. Get a free Spamhaus Data Query Service (DQS) key and query `<key>.dbl.dq.spamhaus.net` instead.
3. Treat a refused code as "unknown", never as clean, and alert on it.

`reference/health_check.sh` handles these codes:

```bash
./reference/health_check.sh getacme.com tryacme.com
# === getacme.com ===
# MX     ok: 1 smtp.google.com.
# SPF    ok
# DMARC  ok
# DKIM   ok
# DBL    clean
# SURBL  clean
```

What to do on a listing:

| Listing | Action, same day |
|---|---|
| Spamhaus DBL | Stop all sending from the domain, cold and warmup. Swap in a spare domain. Find the cause (list source, complaint spike) before any delisting request. |
| SURBL | Rest the domain: cold 0 to 2 a day, follow-ups only (no first emails), warmup about 25 a day. Request removal (below). |
| Other lists (UCEPROTECT, Barracuda, SORBS) | Check whether the list is IP-based. Google and Microsoft own the sending IPs for hosted mailboxes, so IP lists rarely apply to you. Note it and watch placement. |

## Kill switches

These numbers stop sending without waiting for a meeting. Write them into your automation so a script acts and a person is told.

| Signal | Threshold | Action |
|---|---|---|
| Hard bounces, first 48 hours of a campaign | 2% or more | Pause the campaign; re-verify the list |
| Hard bounces, any campaign | Over 3% on 200+ sends | Pause the campaign the same day |
| Unsubscribes or removal requests | Over 0.5% on 200+ sends in 7 days | Stop loading new leads into that campaign or segment |
| Bounces in a segment | Over 2% on 200+ sends in 7 days | Stop loading new leads into that segment |
| Spamhaus DBL listing | Any | Stop the domain; swap in a spare |
| SURBL listing | Any | Rest the domain at 0 to 2 a day, follow-ups only |
| Seed placement | Under 80% on 5+ seed emails in 14 days | Rest the domain |
| Seed placement | Under 70% | 7-day rest, then retest |
| Warmup spam count | Any during the gate; 3+ in a week on a live mailbox | Pull the mailbox from campaigns |
| Google Postmaster spam rate | 0.1% or more | Find the campaign causing complaints and pause it |
| Google Postmaster spam rate | Near 0.3% | Stop all cold sending from the domain; Google penalizes senders above 0.3% |
| Domain reply rate | 40%+ under the fleet average on 300+ sends, with the exact test below under 0.05 | Investigate (placement, list, copy); rest if placement or a blocklist confirms |

One operator's measured result: hard bounces of 1.7% across 8,935 people emailed (to 16 Nov 2026), with every address verified before the first send. Keep bounces well under the 2% line.

## Google Postmaster Tools

Postmaster Tools shows how Gmail sees your domain: spam rate reported by Gmail users, domain and IP reputation, authentication pass rates and delivery errors.

Setup per domain:

1. Go to postmaster.google.com and sign in with any Google account your team controls.
2. Add the domain (`getacme.com`).
3. Publish the TXT verification record it gives you, then click Verify.
4. Wait. Data appears only on days when the domain sends enough mail to Gmail users (Google does not publish the exact floor, but low-volume cold domains often show gaps).

Thresholds:

| Metric | Healthy | Act |
|---|---|---|
| User-reported spam rate | Under 0.1% | 0.1% or more |
| Spam rate ceiling | Never reach 0.3% | Stop sending from the domain |
| SPF, DKIM, DMARC success | 100% | Anything lower: check DNS |
| Compliance status (bulk sender requirements) | Compliant | Fix the listed item |

Microsoft's equivalent, SNDS, reports on IP addresses you own. With Google Workspace or Microsoft 365 mailboxes you do not own the IPs, so SNDS rarely applies. Microsoft's own sender support page handles Outlook.com delivery issues.

## The placement gauge

Seed tests are small samples. Your real mail gives a bigger one. An out-of-office reply arrives only when your email reached the inbox, and so does a human reply. So, per sending domain:

```text
gauge = (out-of-office replies + human replies) per 1,000 first emails, over 14 days
```

How to use it:

1. Compute it for every domain over the same 14-day window. Compare domains with each other inside that window only. A holiday week raises out-of-office replies for every domain, so gauges from different months are not comparable.
2. Rank domains with 100+ first emails into thirds. Note the fleet median.
3. Flag a domain when its count is much lower than the fleet would predict, using an exact binomial test: given the domain's sends and the fleet's rate on the same days, how likely is a count this low by chance? Under 10% (gauge) or 5% (reply rate) counts as a real shortfall.
4. Small domains need patience. At about 7 replies per 1,000, a domain needs about 300 first emails before even zero replies is a significant signal.
5. A flagged domain gets a seed test. If seeds or a blocklist confirm a problem, rest it. If not, look at the list and copy it received.

One operator's measured result: the fleet gauge ran at about 7 out-of-office plus human replies per 1,000 first emails over a 14-day window (Dec 2026).

The same test works on human reply rate alone, over 28 days, with a 300-send floor and a 40% gap: that is the "domain reply rate" kill switch above.

## Domain rotation and resting

| State | Cold a day per mailbox | Warmup a day | Enters when | Leaves when |
|---|---|---|---|---|
| Live | 20 | 10 to 20 | Passed the gate | Any kill switch |
| Resting | 0 to 2, follow-ups only | about 25 | SURBL listing, low seeds, flagged gauge | 7+ days, seeds 85%+, no listing |
| Stopped | 0 | 0 | Spamhaus DBL, broken auth, account suspension | Cause fixed and delisted; then back through warmup |
| Spare | 0 | 20 to 30 | Warmed, held in reserve | Swapped in for a resting or stopped domain |
| Retired | 0 | 0 | Rested twice in 90 days, or delisting refused | Never; keep the registration for a year |

Rotation rules:

1. Keep 1 warmed spare per 4 live domains, so a swap takes minutes.
2. Move a rested domain back to live in steps (5, 10, 15, 20 a day), like a new mailbox.
3. Never move leads from a bad domain to a good one in bulk to "rescue" a campaign. If the list caused the problem, it will burn the next domain too.

## Publish an email policy and request delisting

Blocklist operators ask who you are and how you send. A public policy page on your main site answers both, and some removal forms ask for its link.

Template for `https://acme.com/email-policy` (edit every line to match how you actually send):

```markdown
# Email policy

Acme sends business email to named people at companies, at their work address,
about topics related to their role.

## Who we email
- Named people at companies, at work addresses. No consumer lists.
- Every address is verified before the first email. Failed addresses are removed.

## How we send
- Each mailbox sends at most 20 cold emails a day.
- A sequence has three emails or fewer.
- SPF, DKIM and DMARC pass on every message.

## Opt-out
- Every email tells the reader how to stop further mail.
- A reply stops the sequence at once.
- An opt-out removes the address from all our campaigns for good.

## Abuse reports
Write to abuse@acme.com. We answer within two working days and pause the
source while we check.

Updated <date>.
```

Delisting steps:

1. Fix the cause first: pause the campaign, re-verify the list, remove the segment that produced complaints.
2. Look up the domain on the list's own site (Spamhaus: check.spamhaus.org; SURBL: surbl.org lookup).
3. Use the list's removal form. Give: the domain, what it is (a sending domain for `acme.com` that redirects there), how you send (the policy above), the policy link, a monitored contact address, and what you changed.
4. Submit one domain at a time, by hand. Removal forms use bot checks; do not script them.
5. Record the request date and reference number in the fleet sheet.
6. Keep the domain resting until the lookup comes back clean. Removal is at the list's discretion; plan with spares, not with delisting.

## Checklist

- [ ] Daily DKIM watch and health check run by cron, alerts to a channel a person reads
- [ ] Blocklist lookups use your own resolver or a DQS key; refused answers alert as "unknown"
- [ ] Kill switches coded with the thresholds above
- [ ] Postmaster Tools verified for every sending domain
- [ ] Weekly gauge or reply-rate check per domain
- [ ] 1 warmed spare per 4 live domains
- [ ] Email policy page published on the main site

Next: [A7. Copy checklist](a7-copy-checklist.md)
