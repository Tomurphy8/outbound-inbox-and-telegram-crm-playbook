# C4. Runbook

Your first cold campaign starts after a 7-day domain wait and a 21-day warmup, with an owner for every step.

Do the day-one setup, follow the warmup calendar, pass the gate, then run the weekly routine.

In this doc:

- [Roles](#roles)
- [Planning figures](#planning-figures)
- [Day-one setup](#day-one-setup)
- [14-day warmup calendar](#14-day-warmup-calendar)
- [Weekly health routine](#weekly-health-routine)
- [Troubleshooting](#troubleshooting)

## Roles

Do the steps in order. Each links to its detail.

| Role | Does |
|---|---|
| Owner | Buys, creates vendor accounts, approves sends and spend |
| Operator | Runs commands, checks results, keeps notes (can be a person with Claude Code) |

## Planning figures

Use these ranges to plan. Your own list, offer and market set the real numbers. "One operator's measured result" means one B2B outbound program in 2025 and 2026. These figures are not benchmarks.

| Measure | Plan for | Source |
|---|---|---|
| Time from domain purchase to first cold send | 4 to 5 weeks (7 days domain age, 21 days warmup, ramp) | this playbook's gates |
| Cold sends per inbox per day after the ramp | 20 | this playbook's cap |
| Hard bounce rate with verified lists | under 2% | one operator's measured result: 1.7% of 8,935 people (to Nov 2026) |
| Gmail primary-inbox placement on seed tests | 70% to 90% | one operator's measured result: 72% to 74% over 86 seed mails per version (Nov to Dec 2026) |
| Human reply rate, cold email | 0.3% to 1.5% of people reached | one operator's measured result on 7,670 leads: 1.29% Google-hosted, 0.33% Microsoft 365-hosted, 0 of 139 behind security gateways (Nov 2026) |
| Out-of-office plus human replies | about 7 per 1,000 first emails | one operator's measured result, fleet level, 14 days (Dec 2026) |
| Telegram response, warm and relevant contacts | no range; depends on the relationship | one operator's measured result: about 30% on a defined B2B list where the sender was known in the niche (2025 to 2026) |
| Cost per 1,000 cold sends | $19 to $33 | [C3](c3-pricing.md), prices read Nov to Dec 2026 |

The same program found two patterns in Nov 2026:

- All 16 of its `.info` sending domains landed on the SURBL blocklist. Only 1 of its 9 `.com` domains did ([A1](a1-domains.md)).
- Companies on Microsoft 365 replied at about a quarter of the rate of companies on Google ([A3](a3-inboxes.md)).

## Day-one setup

Plan one working day of Operator time over about a week.

### Day 0: buy and point domains

1. **Owner:** pick sending domains: one `.com` per 2 to 3 inboxes, plus 1 spare per 4 live domains. Pick names close to the brand: `getacme.com`, `tryacme.com` ([A1](a1-domains.md)).
2. **Owner:** buy them with WHOIS privacy and auto-renew on, and no add-ons ([C3](c3-pricing.md) for cost).
3. **Operator:** set a 301 redirect from each sending domain to the main domain `acme.com`, or a one-page site that names the company.
4. **Operator:** dry-run the mail DNS records, then apply:

```bash
set -a; . ~/.config/outbound-playbook/env; set +a
./reference/dns_records.sh getacme.com            # dry run: prints MX, SPF, DMARC
./reference/dns_records.sh getacme.com --apply    # writes them through the DNS provider API
```

5. **Operator:** check the records resolve ([A2](a2-dns-auth.md)):

```bash
dig +short MX getacme.com
dig +short TXT getacme.com | grep spf1
dig +short TXT _dmarc.getacme.com
```

6. **Owner:** register each domain in Google Postmaster Tools (postmaster.google.com) and add the TXT verification record.

Wait 7 days with DNS set before inboxes enter warmup. Do steps 7 to 12 in that time.

### Days 1 to 7: inboxes, DKIM, connections

7. **Owner:** create or confirm the Google Workspace tenant and a super-admin. **Operator:** set up the Admin SDK service account ([A3](a3-inboxes.md)).
8. **Operator:** add the domain and create users for real team members, dry run first:

```bash
python3 reference/provision_users.py --domain getacme.com --users "jordan:lee,casey:park"            # dry run
python3 reference/provision_users.py --domain getacme.com --users "jordan:lee,casey:park" --apply
```

9. **Operator:** generate DKIM in Google Admin (Apps > Google Workspace > Gmail > Authenticate email), 2048-bit, selector `google`. Publish it, then click Start authentication:

```bash
./reference/dns_records.sh getacme.com --dkim 'v=DKIM1; k=rsa; p=<key from Admin console>' --apply
dig +short TXT google._domainkey.getacme.com
```

10. **Each user:** sign in, set a password, and turn on 2-step verification. Connect the inbox to the sequencer by OAuth, or by SMTP with an app password ([A3](a3-inboxes.md), [A5](a5-sequencer.md)).
11. **Operator:** connect each inbox to Smartlead and set warmup (dry run first):

```bash
python3 reference/connect_smartlead.py list
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com --per-day 30 --rampup 2 --reply-rate 35
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com --per-day 30 --rampup 2 --reply-rate 35 --apply
python3 reference/connect_smartlead.py cap --email jordan@getacme.com --max-per-day 0 --apply   # no cold sends during warmup
```

12. **Operator:** run the health check. Every line must say ok or clean:

```bash
./reference/health_check.sh getacme.com tryacme.com
```

### Day 7: CRM and alerts

13. **Owner:** create the ChainBD account, connect Telegram, and set My Company Name, folders, stages and tags ([B2](b2-setup.md)).
14. **Owner:** create a ChainBD API key with the `contacts` scope for the reply sync, and a `read` key for reports. **Operator:** store them in the env file (mode 600).
15. **Operator:** test:

```bash
python3 reference/chainrm_client.py settings
```

16. **Operator:** create an alert bot or Slack webhook, send a test alert, and install the crontab ([C1](c1-automation-and-agents.md)):

```bash
crontab reference/crontab.example && crontab -l
```

17. **Operator:** record the baseline DKIM keys:

```bash
python3 reference/dkim_watch.py run
```

## 14-day warmup calendar

Day 1 follows the 7-day domain wait. Set warmup to start at 5 a day, ramp +2 a day, plateau at 30, reply rate 35% ([A4](a4-warmup.md)). Keep the cold daily cap at 0.

| Day | Warmup emails per inbox | Check | Who |
|---|---|---|---|
| 1 | 5 | Warmup active on every inbox; no connection errors | Operator |
| 2 | 7 | Health check green; DKIM watch quiet | Cron, Operator reads alert channel |
| 3 | 9 | Sent count matches plan, 0 in spam | Operator |
| 4 | 11 | Postmaster Tools verified per domain (data comes later) | Operator |
| 5 | 13 | Warmup spam count still 0 | Operator |
| 6 | 15 | Build and verify the first lead list ([A7](a7-copy-checklist.md) for copy) | Operator |
| 7 | 17 | First seed test, 1 message per inbox; record inbox, spam, tabs | Operator |
| 8 | 19 | Fix any domain with spam placement | Operator |
| 9 | 21 | Draft and score copy; second-agent review | Operator, agent |
| 10 | 23 | Smartlead warmup reputation at or near 100% | Operator |
| 11 | 25 | Owner reviews copy and list | Owner |
| 12 | 27 | Draft campaign: plain text, tracking off, stop on reply, sending window, unsubscribe line | Operator |
| 13 | 29 | Second seed test | Operator |
| 14 | 30 | Gate check 1: 14 days, 0 warmup spam, seed placement 85%+ | Operator reports, Owner decides |

### Days 15 to 21

| Day | Warmup | Check |
|---|---|---|
| 15 to 20 | Hold at 30 a day | Seed test every 2 to 3 days; health check daily; no cold sends on new domains |
| 21 | Hold | Gate check 2: 21 days, 0 warmup spam, seed placement 85%+ (aim 90%) for 7 days, all health checks clean |

An inbox that passes gate 1 but fails gate 2 can send 5 cold a day. One that fails gate 1 stays in warmup until the Operator finds the cause.

### Cold ramp after the gate

Keep warmup on at 10 to 20 a day while campaigns run.

| Week after gate | Cold sends per inbox per day | Total per inbox incl. warmup |
|---|---|---|
| 1 | 5 | about 20 to 25 |
| 2 | 10 | about 25 to 30 |
| 3 | 15 | about 30 to 35 |
| 4 onward | 20 (cap) | under 50 |

Bounces must be under 2% at 48 hours after the first sends. Over 3% on 200+ sends, pause the campaign that day and verify the list again.

## Weekly health routine

Every Monday, about 30 minutes. An agent runs the checks (deliverability-health-check skill), and a person decides the actions.

- [ ] Health check clean: MX, SPF, DKIM, DMARC on every domain
- [ ] DKIM keys unchanged since last week (dkim_watch log)
- [ ] Spamhaus DBL clean. If listed: stop the domain today and swap in a spare
- [ ] SURBL clean. If listed: rest at 2 a day, follow-ups only, request removal
- [ ] Bounce rate per campaign under 2% (7 days)
- [ ] Unsubscribe and removal rate under 0.5% on 200+ sends (7 days)
- [ ] Reply rate per domain (28 days): flag any domain 40%+ under the fleet on 300+ sends
- [ ] Seed placement per domain (14 days): rest any domain under 80% on 5+ seeds
- [ ] Google Postmaster: spam rate under 0.1%, reputation not Low or Bad
- [ ] Warmup on and connected for every inbox
- [ ] Sequencer contacts under 80% of the plan limit
- [ ] ChainBD: each positive reply this week has a contact, tags and an opportunity
- [ ] ChainBD: `do-not-contact` tag on every removal request
- [ ] Telegram: @SpamBot shows no limit on any sender
- [ ] Copy: compare versions with 1,000+ people reached; replace the weaker
- [ ] Notes: this week's changes and next week's plan

## Troubleshooting

| Symptom | Likely cause | Check | Fix |
|---|---|---|---|
| DKIM shows missing | Not published, wrong selector, or authentication not started | `dig +short TXT google._domainkey.getacme.com` | Publish the exact Admin value (255-character strings if the host needs it); click Start authentication |
| DKIM watch alerts "changed" | Key rotated in Admin, or DNS edited | Compare the new `p=` value with Admin | Accept the new baseline if you rotated it; else find who changed DNS |
| SPF `permerror` | Over 10 DNS lookups, or two SPF records | `dig +short TXT getacme.com \| grep spf1` (one record only); count `include:` lookups | Merge into one record; drop includes for services that do not send here |
| DMARC fails while SPF and DKIM pass | DKIM `d=` or envelope domain differs from From | Authentication-Results header of a test email | Sign with the domain's own DKIM key; send from its own inbox, not a shared relay |
| Bounces over 2% | Old or unverified list, catch-all domains, import typos | Sequencer bounce reasons | Pause; verify again; drop invalid and unknown; keep catch-all only where the pattern delivered before |
| Seed tests land in spam | Domain or inbox too new, links or tracking, weak engagement | Seed results per inbox and domain | Extend warmup; remove step-1 links and tracking; lower the cap; check copy for spam words |
| Spamhaus DBL listing | Spam reports or trap hits | `dig +short getacme.com.dbl.spamhaus.org` from your own resolver | Stop all sending from it today; swap in a spare; review the list source; request delisting after the fix |
| SURBL listing | Domain seen in reported mail | `dig +short getacme.com.multi.surbl.org` from your own resolver | Rest at 2 a day, follow-ups only; publish an email policy page; request removal |
| Postmaster spam rate red (0.3%+) or reputation Bad | Recipients mark mail as spam | Postmaster charts | Stop new sends from the domain; narrow the list to one segment; make the removal line clearer; restart slowly after 2 weeks |
| App password rejected | 2-step verification off, app passwords blocked by policy, or a typo | User's Google security page | Turn on 2-step verification; allow it in Admin; create a new app password; prefer OAuth |
| OAuth connection drops | Password changed, token revoked, or admin policy changed | Sequencer shows the inbox disconnected | Reconnect by OAuth; trust the sequencer's app in Admin (API controls) |
| Smartlead warmup stuck at 0 sent | Inbox disconnected, IMAP off, or warmup off | `connect_smartlead.py list`; inbox status in the app | Reconnect; turn IMAP on in Admin; enable warmup again |
| Warmup emails land in spam | Weak inbox reputation, incomplete DNS | Warmup spam count | Fix DNS; lower warmup volume; hold cold sends until spam count is 0 for 7 days |
| ChainBD 401 | Wrong or revoked key, or the Telegram session ended | `chainrm_client.py whoami`; Telegram Settings > Devices | Create a new key; reconnect Telegram in the app |
| ChainBD 403 with a scope message | Key lacks the scope | `chainrm_client.py whoami` shows scopes | Create a key with the smallest scope that works; never give agents admin |
| ChainBD 403 `upgradeRequired` | Plan limit hit (campaigns, steps, deals) | Response `limitName` | Complete or delete old items, or upgrade |
| ChainBD 429 | Over 30 sends a minute, same dialog within 30 seconds, or 60 writes a minute | `Retry-After` header | Wait, retry once, then slow down |
| Telegram messages fail, or account limited | Recipients reported messages as spam | @SpamBot in Telegram | Stop new outreach from the account; answer only inbound; review [B5](b5-telegram-outreach-rules.md); restart slower, with warm contacts only |
| ChainBD campaign stuck in draft | Not started, no recipients, or no scheduled time | `chainrm_client.py campaigns` shows status and recipients | Add recipients; a person starts it in the app |
| Positive reply not in CRM | Webhook down, poll failed, or dedup blocked creation | Reply log and CRM sync log | Re-run the sync; fix the job; check for a duplicate contact |
| Two teammates messaged the same person | No owner tag; no live-thread check | Contact tags and message log | Tag `owner:<name>`; check the live thread before every send |

## Retiring a domain

1. Stop cold sends from all its inboxes. Let running follow-ups finish only if the domain is not on DBL.
2. Lower its warmup volume, or remove the inboxes and cancel the seats.
3. Make a warmed spare live.
4. Keep the domain registered for its renewal year, with DNS and the redirect in place, so nobody else can buy it.

Next: back to the [README](../README.md)
