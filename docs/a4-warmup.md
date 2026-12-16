# A4. Warmup

Cold email from new inboxes stays out of the spam folder, because each inbox builds a sending history first.

Warm up each inbox for 14 to 21 days, pass the gate, then raise cold volume from 5 to 20 a day over 4 weeks.

In this doc:

- [Settings](#settings)
- [Day-by-day ramp (days 1 to 21)](#day-by-day-ramp-days-1-to-21)
- [The gate](#the-gate)
- [Cold ramp after the gate](#cold-ramp-after-the-gate)
- [Seed placement tests](#seed-placement-tests)

## What warmup does

A new inbox on a new domain has no history. If it sends 40 cold emails on day one, filters treat it as spam.

Warmup services (in Smartlead and Instantly, or standalone) run a pool of real inboxes that email each other. Your inbox sends a few emails to the pool each day, and the number rises slowly.

Pool inboxes open them, move them out of spam, mark some as important and reply to a share. Email providers see steady volume and replies, so the reputation of the inbox and its domain rises.

## What warmup does not fix

- A bad list. Bounces, spam complaints and spam-trap hits quickly outweigh warmup.
- Broken authentication. Check [A2](a2-dns-auth.md) first, or warmup with failing DKIM wastes three weeks.
- Placement with real buyers. Their filters (especially security gateways) differ from the pool. Measure with seed tests.
- The daily cap. A warmed inbox still sends at most 20 to 25 cold emails a day.

## Settings

Smartlead warmup settings (Instantly uses other names for the same controls):

| Setting | Value | Notes |
|---|---|---|
| Start volume | 5 a day | Day 1 |
| Daily ramp-up | +2 a day | +3 is fine for inboxes on domains older than 30 days |
| Plateau (total warmup per day) | 30 a day | Range 20 to 35 |
| Reply rate | 35% | Share of warmup emails that get a reply |
| Keep warmup on during campaigns | Yes, at 10 to 20 a day | Never off on a live inbox |
| Custom warmup identifier tag | On, if offered | Leave the default |

Set these per inbox in the UI, the API or the reference script:

```bash
# Dry run: prints the request, sends nothing
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com \
  --per-day 30 --rampup 2 --reply-rate 35

# Apply
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com \
  --per-day 30 --rampup 2 --reply-rate 35 --apply
```

## Day-by-day ramp (days 1 to 21)

Day 0 is the day you connect the inbox. The domain must already be 7+ days old with DNS set (see [A1](a1-domains.md)). The warmup service follows this ramp by itself.

| Day | Warmup emails sent | Cold emails | Check |
|---|---|---|---|
| 1 | 5 | 0 | Inbox connected, warmup status "active" |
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

## The gate

An inbox starts cold sends only when it passes every check:

| Check | Pass |
|---|---|
| Days in warmup | 14 minimum; 21 before full allocation |
| Warmup spam count | 0 in the last 7 days |
| Seed placement | 85% or better in the primary inbox for 7 days (aim for 90%) |
| Authentication | `health_check.sh` exits 0 for the domain |
| Blocklists | Domain clean on Spamhaus DBL and SURBL |

An inbox that fails stays in warmup for another week, then gets a new check. After 5 weeks of failures, check the domain (see [A6](a6-deliverability-monitoring.md)).

## Cold ramp after the gate

Raise cold volume over 4 weeks. Warmup continues at 10 to 20 a day:

| Week after the gate | Cold emails a day per inbox | Warmup a day | Total a day |
|---|---|---|---|
| Week 1 | 5 | 20 | 25 |
| Week 2 | 10 | 20 | 30 |
| Week 3 | 15 | 15 | 30 |
| Week 4 onward | 20 (cap) | 10 to 20 | 30 to 40 |

- Daily cap: 20 to 25 cold emails per inbox. This playbook uses 20.
- Absolute ceiling: 50 emails a day per inbox, cold plus warmup plus follow-ups.

To add capacity, add inboxes and domains. Do not raise the daily cap.

## Keep warmup on during campaigns

Keep warmup at 10 to 20 a day during campaigns. Cold traffic gets a few percent of replies at best, and warmup balances it with opens, replies and spam rescues. Inboxes that stop warmup often lose placement within weeks.

## When to pause warmup

Pause warmup only in these cases:

1. DKIM is missing or failing. Fix DNS, confirm with a header test, then start warmup again.
2. The domain is on Spamhaus DBL. Stop all mail from the domain while you investigate.
3. Google or Microsoft suspends or locks the inbox. Solve the account problem first.
4. You retire the inbox.

For a SURBL listing or low placement, rest the domain: cold 0 to 2 a day, warmup about 25 a day (see [A6](a6-deliverability-monitoring.md)).

## Read warmup stats

Smartlead shows these per inbox, and the API returns them through `GET /email-accounts/{id}/warmup-stats`.

| Stat | What it means | Good | Act when |
|---|---|---|---|
| Sent | Warmup emails sent | Follows the ramp | Flat at 0: warmup off, or SMTP failing |
| Landed in inbox | Pool inboxes that saw it in the inbox | Near 100% | Below 90% for 3+ days |
| Landed in spam | Pool inboxes that found it in spam | 0 | Any count above 0 during the gate |
| Reputation / health score | Vendor score from the above | 95%+ | Below 90%: pull from campaigns |
| Replies received | Pool replies | Near the reply-rate setting | Near 0: IMAP connection broken |

Pool rescues make these rates read high. Use them only as a floor check.

## Seed placement tests

A seed test sends your live copy from a real inbox to test addresses. It records where each email lands: primary inbox, a tab (Promotions, Updates), spam, or missing.

| Method | Setup | Covers |
|---|---|---|
| A placement service such as GlockApps | Send to its seed list; read the report. Free $0, Essential $59, Growth $99, Enterprise $129 a month (read 16 Dec 2026) | Gmail, Outlook, Yahoo and others |
| Your own seed addresses | 3 to 5 Gmail or Workspace plus 3 to 5 Outlook or Microsoft 365 addresses with no filters | What you set up |

1. Never open, reply to or rescue seed mail. Any action teaches the filter.
2. Send each seed test as a separate one-lead campaign, apart from real prospects.
3. Use the live copy, because copy changes placement.
4. Cover both Google and Microsoft. One operator ran Google seeds only and left Outlook and Yahoo untested.
5. Record the date, sending domain, inbox, seed provider and folder.

| Seed placement (14 days, 5+ seed emails per domain) | Action |
|---|---|
| 85% or better primary inbox | Domain may send (or keep sending) |
| 80% to 85% | Watch; no new volume |
| Under 80% | Rest the domain (cold 0 to 2 a day) |
| Under 70% | 7-day rest, then retest |

Real cold mail places below warmup figures. One operator's measured result: 21 days of daily Gmail seed tests (24 Nov to 14 Dec 2026). Copy with money terms and copy without placed 62 of 86 (72%) and 64 of 86 (74%) in the primary inbox. The 2-point gap was not significant.

## Checklist

- [ ] Domain aged 7+ days with DNS before warmup starts
- [ ] Warmup set: start 5, ramp +2, plateau 30, reply rate 35%
- [ ] Seed addresses on both Google and Microsoft
- [ ] Gate: 14 to 21 days, 0 spam, 85%+ seed placement for 7 days, health check clean
- [ ] Cold ramp 5, 10, 15, then 20 a day
- [ ] Warmup left on at 10 to 20 a day during campaigns

Next: [A5. Sequencer](a5-sequencer.md)
