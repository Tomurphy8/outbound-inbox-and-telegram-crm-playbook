# A6. Deliverability monitoring

You see a broken DKIM record or a blocklist listing within a day, and you stop the damage before more mail lands in spam.

Run the checks below every day and week, and stop sending when a number crosses its line.

In this doc:

- [The routine](#the-routine)
- [DKIM watch](#dkim-watch)
- [Blocklists](#blocklists)
- [Kill switches](#kill-switches)
- [The placement gauge](#the-placement-gauge)
- [Domain rotation and resting](#domain-rotation-and-resting)

## The routine

A DNS cleanup can delete a DKIM record, and a stale list can put a domain on a blocklist, within a week.

| When | Check | Tool | Pass |
|---|---|---|---|
| Daily, early morning | DKIM, SPF, DMARC, MX on every domain | `reference/dkim_watch.py`, `reference/health_check.sh` | All present, DKIM key unchanged |
| Daily | Blocklists: Spamhaus DBL and SURBL | `reference/health_check.sh` | Not listed |
| Daily | Bounce and unsubscribe rates per campaign (7-day window) | Sequencer stats | Under the kill-switch lines below |
| Daily | Warmup spam count and reputation per inbox | Sequencer warmup stats | 0 spam, score 95%+ |
| Daily | Seed placement per domain | Placement service or own seeds ([A4](a4-warmup.md)) | 85%+ primary inbox over 14 days |
| Weekly (Monday) | Reply rate per domain against the fleet | Placement gauge (below) | No domain flagged |
| Weekly | Google Postmaster Tools per domain | postmaster.google.com | Spam rate under 0.1% |
| Weekly | Microsoft SNDS (if you send from your own IPs) | sendersupport.olc.protection.outlook.com/snds | Green |
| Monthly | Renewals, spares, retired domains | Fleet sheet | 1 spare per 4 live domains |

Run the daily checks with cron and send results to Telegram or Slack ([C1](c1-automation-and-agents.md)).

## DKIM watch

A broken DKIM record gives no error, and the mail lands in spam. Common causes are a DNS host migration, a key rotation without a DNS update, or a reseller that provisions the domain again.

`reference/dkim_watch.py` runs every morning:

1. Look up `<selector>._domainkey.<domain>` (selector `google` for Google, `selector1` and `selector2` for Microsoft).
2. Confirm `v=DKIM1` and a non-empty `p=` key, and estimate the key length.
3. Compare a fingerprint of the key with yesterday's.
4. On a missing, empty or changed key, hold the domain (cold sends 1 a day or 0) and alert.
5. When the key is back and stable, release the hold and send one "fixed" note.

```bash
# Dry run: prints results and the alert it would send
python3 reference/dkim_watch.py --domains getacme.com,tryacme.com,acmehq.com

# Live: writes state and sends alerts
python3 reference/dkim_watch.py --domains-file ~/.config/outbound-playbook/domains.txt --apply
```

## Blocklists

Check every sending domain against two lists:

| List | What it lists | Lookup | Listed answer | Refused answer |
|---|---|---|---|---|
| Spamhaus DBL | Domains seen in spam | `dig +short getacme.com.dbl.spamhaus.org` | `127.0.1.x`. The x gives the reason: 2 spam, 4 phishing, 5 malware, 6 botnet C&C, 102 to 106 abused-legit variants. | `127.255.255.252`, `.254` or `.255`: your resolver was refused |
| SURBL multi | Domains seen in message bodies and abuse reports | `dig +short getacme.com.multi.surbl.org` | `127.0.0.x` with x other than 1. The x is a bitmask; 64 means the abuse list. | `127.0.0.1`: the query was blocked |

No answer (empty output) means not listed.

Spamhaus and SURBL refuse queries from large public resolvers (Google `8.8.8.8`, Cloudflare `1.1.1.1`, many cloud defaults). A naive script then reports "listed", or reports every domain clean. Fix it:

1. Run your own resolver on the monitoring server (for example `unbound`), or
2. Query `<key>.dbl.dq.spamhaus.net` with a free Spamhaus Data Query Service (DQS) key.
3. Treat a refused code as "unknown" and alert.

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


| Listing | Action, same day |
|---|---|
| Spamhaus DBL | Stop all sending, cold and warmup. Swap in a spare. Find the cause (list source, complaint spike) before you request delisting. |
| SURBL | Rest the domain: cold 0 to 2 a day, follow-ups only (no first emails), warmup about 25 a day. Request removal (below). |
| Other lists (UCEPROTECT, Barracuda, SORBS) | Most are IP lists, and Google and Microsoft own the IPs of hosted inboxes. Note it and watch placement. |

## Kill switches

A kill switch is a number that stops sending at once. Code these into your automation, so a script acts and a person gets an alert.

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
| Warmup spam count | Any during the gate; 3+ in a week on a live inbox | Pull the inbox from campaigns |
| Google Postmaster spam rate | 0.1% or more | Find the campaign causing complaints and pause it |
| Google Postmaster spam rate | Near 0.3% | Stop all cold sending from the domain |
| Domain reply rate | 40%+ under the fleet average on 300+ sends, exact test under 0.05 | Check placement, list and copy; rest if confirmed |

One operator's measured result: hard bounces of 1.7% across 8,935 people emailed, all verified first (to 16 Nov 2026).

## Google Postmaster Tools

Postmaster Tools shows Gmail's spam rate, reputation, authentication and delivery errors for your domain. Set it up for each domain:

1. Go to postmaster.google.com and sign in with any Google account your team controls.
2. Add the domain (`getacme.com`).
3. Publish the TXT verification record it gives you, then click Verify.
4. Wait. Data appears only on days with enough mail to Gmail users, so low-volume domains show gaps.

| Metric | Healthy | Act |
|---|---|---|
| User-reported spam rate | Under 0.1% | 0.1% or more |
| Spam rate ceiling | Under 0.3% | Stop sending from the domain |
| SPF, DKIM, DMARC success | 100% | Anything lower: check DNS |
| Compliance status (bulk sender requirements) | Compliant | Fix the listed item |

Microsoft SNDS covers only IPs you own, so it rarely applies to Google Workspace or Microsoft 365 inboxes. For Outlook.com issues, use Microsoft's sender support page.

## The placement gauge

Seed tests are small samples. Out-of-office and human replies arrive only when your email reached the inbox, so count both per sending domain:

```text
gauge = (out-of-office replies + human replies) per 1,000 first emails, over 14 days
```

1. Compute it for every domain over the same 14-day window. Do not compare windows, because holidays raise out-of-office counts.
2. Rank domains with 100+ first emails into thirds. Note the fleet median.
3. Flag a domain whose count falls far under the fleet rate in an exact binomial test. Under 10% (gauge) or 5% (reply rate) is a real shortfall.
4. At about 7 replies per 1,000, zero replies means something only after about 300 first emails.
5. Seed-test a flagged domain. Rest it if seeds or a blocklist confirm a problem; if not, check its list and copy.

One operator's measured result: the fleet gauge ran at about 7 per 1,000 first emails over a 14-day window (Dec 2026).

The "domain reply rate" kill switch uses the same test on human replies, over 28 days, with a 300-send floor and a 40% gap.

## Domain rotation and resting

| State | Cold a day per inbox | Warmup a day | Enters when | Leaves when |
|---|---|---|---|---|
| Live | 20 | 10 to 20 | Passed the gate | Any kill switch |
| Resting | 0 to 2, follow-ups only | about 25 | SURBL listing, low seeds, flagged gauge | 7+ days, seeds 85%+, no listing |
| Stopped | 0 | 0 | Spamhaus DBL, broken auth, account suspension | Cause fixed and delisted; then back through warmup |
| Spare | 0 | 20 to 30 | Warmed, held in reserve | Swapped in for a resting or stopped domain |
| Retired | 0 | 0 | Rested twice in 90 days, or delisting refused | Never; keep the registration for a year |

1. Keep 1 warmed spare per 4 live domains, so a swap takes minutes.
2. Move a rested domain back to live in steps (5, 10, 15, 20 a day), like a new inbox.
3. Never move leads in bulk from a bad domain to a good one. A bad list burns the next domain too.

## Publish an email policy and request delisting

Removal forms ask who you are and how you send. Publish this template at `https://acme.com/email-policy` and edit every line to match:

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

1. Fix the cause: pause the campaign, re-verify the list, drop the segment with complaints.
2. Look up the domain on the list's own site (Spamhaus: check.spamhaus.org; SURBL: surbl.org lookup).
3. In the removal form, say the domain is a sending domain for `acme.com` that redirects there. Give the policy link, a monitored contact address and what you changed.
4. Submit one domain at a time, by hand. The forms use bot checks.
5. Record the request date and reference number in the fleet sheet.
6. Keep the domain resting until the lookup is clean, and keep spares ready.

## Checklist

- [ ] Cron runs the daily DKIM watch and health check; alerts go to a channel a person reads
- [ ] Blocklist lookups use your own resolver or a DQS key; refused answers alert as "unknown"
- [ ] Kill switches coded with the thresholds above
- [ ] Postmaster Tools verified for every sending domain
- [ ] Weekly gauge or reply-rate check per domain
- [ ] 1 warmed spare per 4 live domains
- [ ] Email policy page published on the main site

Next: [A7. Copy checklist](a7-copy-checklist.md)
