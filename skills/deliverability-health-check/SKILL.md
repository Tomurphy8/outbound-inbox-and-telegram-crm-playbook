---
name: deliverability-health-check
description: Run the daily and weekly read-only checks on every sending domain and inbox, then report one table row per domain with proposed actions.
---

# Deliverability health check

You find a failing domain before it hurts the rest of the fleet.

Run read-only checks on every sending domain and inbox, then write a short report with proposed actions.

Do not change caps, pause campaigns or send email during the run. A person approves every proposed action.

## When to Use
- Every morning (or read the logs after cron runs the scripts), and every Monday for the weekly review.
- At once when bounces jump, replies drop, or an inbox shows warmup spam.
- Trigger phrases: "check our domains", "deliverability", "are we on a blocklist", "bounce rate is up", "emails going to spam", "weekly health review".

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

"UNKNOWN" means the blocklist refused the resolver (Spamhaus answers 127.255.255.x, SURBL 127.0.0.1).
Set `BLOCKLIST_RESOLVER` or `SPAMHAUS_DQS_KEY` and run again. "UNKNOWN" is a failed check.

## Procedure
1. Load the env: `set -a; . ~/.config/outbound-playbook/env; set +a`.
2. Run `reference/health_check.sh $(grep -v '^#' "$DOMAINS_FILE")`. Exit 0 = clean, 1 = a failure, 3 = only unknowns.
3. Run `python3 reference/dkim_watch.py --domains-file "$DOMAINS_FILE"` (dry run). Note MISSING, EMPTY and CHANGED.
4. Get 7-day and 28-day sequencer stats per campaign and inbox: sent, bounced, unsubscribed, human replies (no out-of-office).
5. Calculate the rates per campaign and per sending domain.
6. Read the 14-day seed placement per domain, and the Postmaster reputation and spam rate.
7. Weekly only: compare each domain's human reply rate with the fleet average.
8. Flag a domain only with 300+ sends, a gap of 40% or more, and an exact binomial p under 0.05. Else write "watch".
9. Write one table row per domain: DNS, DKIM, DBL, SURBL, bounce, unsub, replies per 1,000, placement, Postmaster.
10. Below the table, list the proposed actions, each with its evidence line.
11. Ask the owner to approve each action. Apply only approved actions, and log each with the date.

## Pitfalls
- Public resolvers get every blocklist lookup "refused". A check for "listed" only then shows a clean result.
- At about 7 replies per 1,000, a domain needs about 300 sends before zero replies means anything.
- Holiday weeks raise out-of-office replies. Compare domains inside one window only.
- Microsoft-hosted and gateway-protected recipients reply less (one operator's measured result: 0.33% vs 1.29% for
  Google-hosted). A domain that sent mostly to them can look weak with no deliverability problem.
- An unplanned DKIM key change means someone changed DNS. Find out who before you send.

## Verification
- The report lists every domain in `DOMAINS_FILE`, with no blank cells.
- Every proposed action names its evidence (a number and a window).
- No cap, campaign or DNS record changed during the run without the owner's written approval.
