# A4. Warmup

A new mailbox on a new domain has no sending history. If it sends 40 cold emails on day one, filters treat that volume from an unknown sender as spam. Warmup builds a short, positive history first.

## What warmup does

Warmup services (built into Smartlead and Instantly, or standalone tools) run a pool of real mailboxes that email each other. When your mailbox joins the pool:

1. It sends a small number of normal-looking emails to other pool mailboxes each day, rising slowly.
2. Pool mailboxes open those emails, move them out of spam if they land there, mark some as important, and reply to a share of them.
3. Your mailbox receives and replies to pool emails too.

Mailbox providers see a sender with steady volume, replies and rescues from spam. Reputation for the mailbox and its domain rises.

## What warmup does not do

- It does not fix a bad list. Bounces, spam complaints and spam-trap hits from real cold sends outweigh warmup signals fast.
- It does not fix broken authentication. Check [A2](a2-dns-auth.md) first; warming a mailbox with failing DKIM wastes three weeks.
- It does not guarantee placement with real recipients. Warmup pools are mostly Google and Microsoft mailboxes that behave well; your buyers' filters (especially security gateways) behave differently. Measure with seed tests (below).
- It does not let you skip the volume caps. A warmed mailbox still sends at most 20 to 25 cold emails a day.

## Settings

Reference settings for Smartlead's built-in warmup (Instantly has the same controls under different names):

| Setting | Value | Notes |
|---|---|---|
| Start volume | 5 a day | Day 1 |
| Daily ramp-up | +2 a day | +3 is fine for mailboxes on domains older than 30 days |
| Plateau (total warmup per day) | 30 a day | Range 20 to 35 |
| Reply rate | 35% | Share of warmup emails that get a reply |
| Keep warmup on during campaigns | Yes, at 10 to 20 a day | Never turn it off on a live mailbox |
| Custom warmup identifier tag | On, if offered | Lets the pool filter its own mail; leave the default |

Set these per mailbox through the sequencer's UI or API. The reference script does it from the command line:

```bash
# Dry run: prints the request, sends nothing
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com \
  --per-day 30 --rampup 2 --reply-rate 35

# Apply
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com \
  --per-day 30 --rampup 2 --reply-rate 35 --apply
```

## Day-by-day ramp (days 1 to 21)

Day 0 is the day the mailbox exists and is connected. The domain should already be 7+ days old with DNS set (see [A1](a1-domains.md)).

| Day | Warmup emails sent | Cold emails | Check |
|---|---|---|---|
| 1 | 5 | 0 | Mailbox connected, warmup status "active" |
| 2 | 7 | 0 | |
| 3 | 9 | 0 | Test header shows SPF, DKIM, DMARC pass |
| 4 | 11 | 0 | |
| 5 | 13 | 0 | |
| 6 | 15 | 0 | |
| 7 | 17 | 0 | Warmup spam count 0; first seed placement test |
| 8 | 19 | 0 | |
| 9 | 21 | 0 | |
| 10 | 23 | 0 | |
| 11 | 25 | 0 | |
| 12 | 27 | 0 | |
| 13 | 29 | 0 | |
| 14 | 30 | 0 | Minimum warmup reached; second seed test |
| 15 | 30 | 0 | Daily seed tests start (5 or more seed emails per domain) |
| 16 | 30 | 0 | |
| 17 | 30 | 0 | |
| 18 | 30 | 0 | |
| 19 | 30 | 0 | |
| 20 | 30 | 0 | |
| 21 | 30 | 0 | Gate check (below) |

Sending these by hand is not needed. The warmup service follows the ramp once you set start, ramp-up and plateau.

## The gate

A mailbox may start cold sending only when all of these hold:

| Check | Pass |
|---|---|
| Days in warmup | 14 minimum; 21 before full allocation |
| Warmup spam count | 0 in the last 7 days |
| Seed placement | 85% or better in the primary inbox for 7 days (aim for 90%) |
| Authentication | `health_check.sh` exits 0 for the domain |
| Blocklists | Domain clean on Spamhaus DBL and SURBL |

A mailbox that fails any check stays in warmup for another week, then you check again. A mailbox still failing after 5 weeks is on a domain with a problem: check the domain, not the mailbox (see [A6](a6-deliverability-monitoring.md)).

## Cold ramp after the gate

Warmup continues at 10 to 20 a day while cold volume rises:

| Week after the gate | Cold emails a day per mailbox | Warmup a day | Total a day |
|---|---|---|---|
| Week 1 | 5 | 20 | 25 |
| Week 2 | 10 | 20 | 30 |
| Week 3 | 15 | 15 | 30 |
| Week 4 onward | 20 (cap) | 10 to 20 | 30 to 40 |

Hard limits:

- Cold cap: 20 to 25 a day per mailbox. This playbook uses 20.
- Absolute ceiling: 50 emails a day per mailbox, cold plus warmup plus follow-ups.

To add capacity, add mailboxes and domains. Do not raise the per-mailbox cap.

## Keep warmup on during campaigns

During campaigns, turn warmup down to 10 to 20 a day. Do not turn it off. Live cold traffic produces a low reply rate (a few percent at best). Warmup keeps a steady flow of opens, replies and spam rescues that balances it. Mailboxes that drop warmup when campaigns start often lose placement within weeks.

## When to pause warmup

Pause warmup for a mailbox only when:

1. Authentication is broken (DKIM missing or failing). Fix DNS, confirm with a header test, then resume.
2. The domain is on Spamhaus DBL. Stop all mail from the domain while you investigate.
3. The mailbox is suspended or locked by Google or Microsoft. Resolve the account issue first.
4. You retire the mailbox.

For a SURBL listing or low placement, keep warmup running and rest cold volume instead (see [A6](a6-deliverability-monitoring.md)). A useful setting for a resting domain is cold 0 to 2 a day and warmup about 25 a day.

## Read warmup stats

Smartlead shows per mailbox (and returns through `GET /email-accounts/{id}/warmup-stats`):

| Stat | What it means | Good | Act when |
|---|---|---|---|
| Sent | Warmup emails sent in the period | Follows the ramp | Flat at 0: warmup not running, or SMTP failing |
| Landed in inbox | Pool mailboxes that saw it in the inbox | Near 100% | Below 90% for 3+ days |
| Landed in spam | Pool mailboxes that found it in spam | 0 | Any non-zero count during the gate |
| Reputation / health score | Vendor's own score from the above | 95%+ | Below 90%: pull from campaigns |
| Replies received | Pool replies | Near the reply-rate setting | Near 0: IMAP connection broken |

Warmup inbox rates read high because the pool mailboxes rescue and reply to your mail. Use them as a floor check only. Measure real placement with seed tests.

## Seed placement tests

A seed test sends a real email (your real copy, from your real mailbox) to a set of test inboxes you control or a service controls, then checks where each one landed: primary inbox, a tab (Promotions, Updates), spam, or missing.

Two ways:

| Method | Setup | Covers |
|---|---|---|
| A placement service such as GlockApps | Send to the seed list the service gives you; read the report. Free $0, Essential $59, Growth $99, Enterprise $129 a month (read 16 Dec 2026; check the vendor page) | Gmail, Outlook, Yahoo and others |
| Your own seed inboxes | 3 to 5 Gmail or Workspace inboxes plus 3 to 5 Outlook or Microsoft 365 inboxes that you own, with no filters or rules | What you set up |

Rules for your own seeds:

1. Seed inboxes never reply, never mark as "not spam", never open. Any interaction teaches the filter and skews the result.
2. Send seed tests through a separate one-lead campaign per test, so seed mail never mixes with real prospects.
3. Use the live copy. Copy affects placement, so a test sentence gives a different result.
4. Cover both Google and Microsoft. Seeds on one provider only tell you nothing about the other. One operator ran Google seeds only and had to note that Outlook and Yahoo placement were untested.
5. Record each result: date, sending domain, mailbox, seed provider, folder.

Reading the results:

| Seed placement (14 days, 5+ seed emails per domain) | Action |
|---|---|
| 85% or better primary inbox | Domain may send (or keep sending) |
| 80% to 85% | Watch; no new volume |
| Under 80% | Rest the domain (cold 0 to 2 a day) |
| Under 70% | 7-day rest, then retest |

One operator's measured result: 21 days of daily Gmail seed tests (24 Nov to 14 Dec 2026) placed 62 of 86 (72%) and 64 of 86 (74%) in the primary inbox for two copy versions, one with money terms and one without. The 2-point gap was not significant. Expect real cold mail to place below warmup figures.

## Checklist

- [ ] Domain aged 7+ days with DNS before warmup starts
- [ ] Warmup set: start 5, ramp +2, plateau 30, reply rate 35%
- [ ] Seed inboxes on both Google and Microsoft
- [ ] Gate passed: 14 to 21 days, 0 spam, 85%+ seed placement for 7 days, health check clean
- [ ] Cold ramp 5, 10, 15, then 20 a day
- [ ] Warmup left on at 10 to 20 a day during campaigns

Next: [A5. Sequencer](a5-sequencer.md)
