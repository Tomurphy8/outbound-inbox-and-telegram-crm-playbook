---
name: deliverability-health-check
description: Daily and weekly sending-domain checks (auth records, DKIM key changes, Spamhaus DBL and SURBL listings, bounce, unsubscribe and reply rates against kill-switch limits, seed placement, Google Postmaster status), with one table per domain and proposed actions. Use for "check our domains", "deliverability", "are we on a blocklist", "bounce rate is up", "emails going to spam", "weekly health review".
---

# Deliverability health check

Run read-only checks on every sending domain and mailbox, then write a short report with proposed actions. Do not
change caps, pause campaigns or send email during the run. A person approves every proposed action.

## When to Use
- Every morning (or let cron run the scripts and use this skill to read the logs).
- Every Monday for the weekly review.
- At once when bounces jump, replies drop, or a mailbox shows warmup spam.

## Quick Reference
| Check | Tool | Pass | Action when it fails |
|---|---|---|---|
| MX, SPF, DMARC, DKIM present | `reference/health_check.sh <domains>` | all "ok" | fix DNS today; domain at 0 cold until fixed |
| DKIM key unchanged | `python3 reference/dkim_watch.py --domains-file "$DOMAINS_FILE"` | OK | MISSING or EMPTY: hold the domain |
| Spamhaus DBL | `health_check.sh` | clean | stop all sends from the domain today, swap in a spare |
| SURBL | `health_check.sh` | clean | rest at 2 a day, follow-ups only, request removal |
| Hard bounces, 48 h after first sends | sequencer stats | under 2% | over 3% on 200+ sends: pause the campaign today, re-verify the list |
| Unsubscribe or removal, 7 days | sequencer stats | under 0.5% on 200+ sends | stop loading new leads; review list and copy |
| Seed placement, 14 days | placement tool | 80%+ on 5+ seed mails | under 80%: rest; under 70%: 7-day rest |
| Reply rate per domain, 28 days | sequencer stats | within 40% of fleet average | 40%+ under on 300+ sends: investigate |
| Postmaster spam rate | Google Postmaster Tools | under 0.1% | 0.3% or more: stop cold sends from the domain |
| Warmup | sequencer warmup stats | 0 spam, score 95%+ | pull the inbox from campaigns until it recovers |

"UNKNOWN" from a blocklist means the resolver was refused (Spamhaus answers 127.255.255.x, SURBL 127.0.0.1).
Set `BLOCKLIST_RESOLVER` or `SPAMHAUS_DQS_KEY` and run again. Treat "UNKNOWN" as a failed check.

## Procedure
1. Load the env: `set -a; . ~/.config/outbound-playbook/env; set +a`.
2. Run `reference/health_check.sh $(grep -v '^#' "$DOMAINS_FILE")`. Record each domain's lines. Exit 0 = clean,
   1 = a failure, 3 = only unknowns.
3. Run `python3 reference/dkim_watch.py --domains-file "$DOMAINS_FILE"` (dry run). Note MISSING, EMPTY, CHANGED.
4. Pull per-campaign and per-mailbox stats from the sequencer for 7 and 28 days: sent, bounced, unsubscribed,
   human replies (out-of-office excluded). Compute rates per campaign and per sending domain.
5. Read seed placement per domain for 14 days and Postmaster domain reputation and spam rate.
6. Weekly only: compare each domain's human reply rate with the fleet average. Flag a domain only with 300+ sends,
   a gap of 40% or more, and an exact binomial p under 0.05. Below that, write "watch", not "flag".
7. Write the report: one table row per domain (DNS, DKIM, DBL, SURBL, bounce, unsub, replies per 1,000, placement,
   Postmaster), then a numbered list of proposed actions, each with its evidence line.
8. Stop and ask the owner to approve each action. Apply only approved actions, and log each one with the date.

## Pitfalls
- Public resolvers make every blocklist lookup "refused". A refused lookup looks clean if you only check for "listed".
- Small samples give false signals. At about 7 replies per 1,000, a domain needs about 300 sends in the window before zero replies means anything.
- Holiday weeks raise out-of-office replies everywhere; compare domains inside one window only.
- Microsoft-hosted and gateway-protected recipients reply less (one operator's measured result: 0.33% vs 1.29% for
  Google-hosted). A domain that sent mostly to Microsoft-hosted leads looks weak without a deliverability problem.
- A changed DKIM key that nobody planned means someone touched DNS. Find out who before you send.

## Verification
- The report lists every domain in `DOMAINS_FILE`, with no blank cells.
- Every proposed action names its evidence (a number and a window).
- No cap, campaign or DNS record changed during the run unless the owner approved it in writing.
