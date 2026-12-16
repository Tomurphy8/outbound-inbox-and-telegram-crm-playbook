# C4. Runbook

This is the checklist version of the whole playbook. Follow it in order. Each step links to the doc that explains it.

Roles used below:

| Role | Does |
|---|---|
| Owner | Buys things, creates vendor accounts, approves sends and spend |
| Operator | Runs commands, checks results, keeps notes (can be a person with Claude Code) |

## Day-one setup

Plan one working day of operator time, spread over about a week (DNS and domain age need waiting time).

### Day 0: buy and point domains

1. **Owner:** pick sending domains: one `.com` per 2 to 3 inboxes, plus 1 spare per 4 live domains. Names close to the brand: `getacme.com`, `tryacme.com`, `acmehq.com`, `meetacme.com` ([A1](a1-domains.md)).
2. **Owner:** buy them with WHOIS privacy and auto-renew on, no add-ons ([C3](c3-pricing.md) for cost).
3. **Operator:** set a 301 redirect from each sending domain to the main site `acme.com` (or a one-page site that names the company).
4. **Operator:** plan the mail DNS records in dry-run mode, then apply:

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

### Days 1 to 7: mailboxes, DKIM, connections

7. **Owner:** create or confirm the Google Workspace tenant and a super-admin. **Operator:** set up the service account for the Admin SDK ([A3](a3-inboxes.md)).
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

10. **Each user:** sign in once, set a password, turn on 2-step verification. Then connect the mailbox to the sequencer by OAuth, or create an app password if you connect by SMTP ([A3](a3-inboxes.md), [A5](a5-sequencer.md)).
11. **Operator:** connect each mailbox to Smartlead and set warmup (dry run first):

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

13. **Owner:** create the ChainBD account, connect Telegram, set My Company Name, folders, stages and tags ([B2](b2-setup.md)).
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

Warmup day 1 starts after the 7-day domain age wait. Settings: start 5 a day, ramp +2 a day, plateau 30, reply rate 35% ([A4](a4-warmup.md)). Cold cap stays at 0.

| Day | Warmup emails per inbox | Check | Who |
|---|---|---|---|
| 1 | 5 | Every inbox shows warmup active in Smartlead; no connection errors | Operator |
| 2 | 7 | Health check green; DKIM watch quiet | Cron, Operator reads alert channel |
| 3 | 9 | Warmup stats: sent count matches plan, 0 in spam | Operator |
| 4 | 11 | Postmaster Tools verified for each domain (data appears later) | Operator |
| 5 | 13 | Warmup spam count still 0 | Operator |
| 6 | 15 | Build the first lead list; verify every address ([A7](a7-copy-checklist.md) for copy) | Operator |
| 7 | 17 | First seed placement test, 1 message per inbox; record inbox, spam, tabs | Operator |
| 8 | 19 | Fix any domain with spam placement before it ramps further | Operator |
| 9 | 21 | Draft copy; score it with the checklist; second-agent review | Operator, agent |
| 10 | 23 | Warmup reputation in Smartlead at or near 100% | Operator |
| 11 | 25 | Owner reviews copy and list | Owner |
| 12 | 27 | Build the campaign as a draft: plain text, tracking off, stop on reply, sending window, unsubscribe line | Operator |
| 13 | 29 | Second seed test | Operator |
| 14 | 30 | Gate check 1: 14 days, 0 warmup spam, seed placement 85%+ | Operator reports, Owner decides |

### Days 15 to 21

| Day | Warmup | Check |
|---|---|---|
| 15 to 20 | Hold at 30 a day | Seed test every 2 to 3 days; health check daily; no cold sends on new domains yet |
| 21 | Hold | Gate check 2: 21 days, 0 warmup spam, seed placement 85%+ (aim 90%) for 7 days, all health checks clean |

Inboxes that pass gate 1 but not gate 2 may take a small cold load (5 a day). Inboxes that fail gate 1 stay in warmup and get investigated.

### Cold ramp after the gate

Keep warmup on during campaigns at 10 to 20 a day.

| Week after gate | Cold sends per inbox per day | Total per inbox incl. warmup |
|---|---|---|
| 1 | 5 | about 20 to 25 |
| 2 | 10 | about 25 to 30 |
| 3 | 15 | about 30 to 35 |
| 4 onward | 20 (cap) | under 50 |

Check bounces 48 hours after the first sends. They must be under 2%. Over 3% on 200+ sends: pause the campaign the same day and re-verify the list.

## Weekly health routine

Every Monday, about 30 minutes. An agent can run the checks with the deliverability-health-check skill; a person decides on actions.

- [ ] Health check clean on every domain: MX, SPF, DKIM, DMARC present
- [ ] DKIM keys unchanged since last week (dkim_watch log)
- [ ] Spamhaus DBL: no domain listed. Listed: stop that domain today, swap in a spare
- [ ] SURBL: no domain listed. Listed: rest at 2 a day, follow-ups only, request removal
- [ ] Bounce rate per campaign under 2% (7 days)
- [ ] Unsubscribe and removal rate under 0.5% on 200+ sends (7 days)
- [ ] Reply rate per domain against the fleet (28 days): flag any domain 40%+ under on 300+ sends
- [ ] Seed placement per domain (14 days): rest any domain under 80% on 5+ seeds
- [ ] Google Postmaster: spam rate under 0.1%, domain reputation not Low or Bad
- [ ] Warmup still on for every inbox; no disconnected inboxes
- [ ] Sequencer contact storage under 80% of the plan limit
- [ ] ChainBD: every positive reply from the week has a contact, tags and an opportunity
- [ ] ChainBD: `do-not-contact` tag applied for every removal request
- [ ] Telegram: @SpamBot shows no limit on each sender's account
- [ ] Copy: versions with 1,000+ people reached compared; weaker ones replaced
- [ ] Notes: what changed this week, what to change next week

## Troubleshooting

| Symptom | Likely cause | Check | Fix |
|---|---|---|---|
| DKIM shows missing | Record not published, wrong selector, or Start authentication not clicked | `dig +short TXT google._domainkey.getacme.com` | Publish the exact value from Admin console; split long values into 255-character strings if the DNS host needs it; click Start authentication |
| DKIM watch alerts "changed" | Key rotated in Admin, or DNS edited by someone | Compare the new `p=` value with Admin console | If you rotated it, accept the new baseline; if not, find who changed DNS |
| SPF `permerror` | More than 10 DNS lookups, or two SPF records | `dig +short TXT getacme.com \| grep spf1` (one record only); count `include:` lookups | Merge into one record; remove includes for services that do not send for this domain |
| DMARC fails while SPF and DKIM pass | Alignment: the DKIM `d=` or the envelope domain differs from the From domain | Read message headers (Authentication-Results) in a test email | Sign with the sending domain's own DKIM key; send through the domain's own mailbox, not a shared relay |
| Bounces over 2% | Old or unverified list; catch-all domains; typos in import | Bounce reasons in the sequencer | Pause, re-verify with a verifier, drop invalid and unknown, keep catch-all only on proven patterns |
| Seed tests land in spam | Domain or inbox too new, links or tracking in copy, poor engagement history | Seed results per inbox and per domain | Extend warmup; remove links and tracking from step 1; lower the cap; check copy for spam words |
| Spamhaus DBL listing | Spam reports or trap hits tied to the domain | `dig +short getacme.com.dbl.spamhaus.org` from your own resolver | Stop all sending from the domain today; swap in a spare; review the list source; request delisting only after the cause is fixed |
| SURBL listing | Domain seen in reported mail | `dig +short getacme.com.multi.surbl.org` from your own resolver | Rest the domain at 2 a day, follow-ups only; publish an email policy page; request removal with it |
| Postmaster shows spam rate red (0.3%+) or reputation Bad | Recipients mark mail as spam | Postmaster Tools spam rate and reputation charts | Stop new sends from that domain; tighten the list to one segment; make the opt-out clearer; restart slowly after 2 weeks |
| App password rejected | 2-step verification off, or app passwords blocked by admin policy, or a typo | User's Google account security page | Turn on 2-step verification; allow it in Admin; create a new app password; prefer OAuth |
| OAuth connection drops | Password changed, token revoked, or admin policy changed | Sequencer shows the inbox disconnected | Reconnect by OAuth; trust the sequencer's app in Admin console (API controls) |
| Smartlead warmup stuck at 0 sent | Inbox disconnected, IMAP off, or warmup not enabled | `connect_smartlead.py list`; inbox status in the app | Reconnect; turn IMAP on in Admin; enable warmup again |
| Warmup emails land in spam | Inbox reputation weak, DNS incomplete | Warmup stats spam count | Fix DNS; lower warmup volume; hold cold sends until spam count is 0 for 7 days |
| ChainBD returns 401 | Wrong or revoked key, or the Telegram session ended | `chainrm_client.py whoami`; Telegram Settings > Devices | Create a new key; reconnect Telegram in the app |
| ChainBD returns 403 with a scope message | Key lacks the scope | `chainrm_client.py whoami` shows scopes | Create a key with the needed scope (smallest that works); never use admin for agents |
| ChainBD returns 403 `upgradeRequired` | Plan limit hit (campaigns, steps, deals) | Response `limitName` | Complete or delete old items, or upgrade |
| ChainBD returns 429 | Over 30 sends a minute, same dialog within 30 seconds, or 60 writes a minute | `Retry-After` header | Wait, retry once, then lower the pace |
| Telegram messages not delivered, or account limited | Recipients reported messages as spam | @SpamBot in Telegram | Stop new outreach from the account; answer only inbound; review [B5](b5-telegram-outreach-rules.md); restart at a lower volume with warm contacts only |
| ChainBD campaign stuck in draft | Not started, no recipients, or scheduled time not set | `chainrm_client.py campaigns` shows status and recipient count | Add recipients, then a person starts it in the app |
| Positive reply not in CRM | Webhook down, poll failed, or dedup blocked creation | Reply log and CRM sync log | Re-run the sync for that reply; fix the job; check for a duplicate contact |
| Two teammates messaged the same person | No owner tag; no live-thread check | Contact tags and message log | Tag `owner:<name>`; check the live thread before every send |

## Retiring a domain

1. Stop cold sends from all its inboxes. Let follow-ups to people already in a sequence finish only if the domain is not on DBL.
2. Move its inboxes' warmup to low volume, or remove the inboxes and cancel the seats.
3. Promote a warmed spare domain and its inboxes.
4. Keep the retired domain registered for its renewal year with DNS and redirect in place. Dropping it lets someone else buy a domain that looks like yours.

Next: back to the [README](../README.md)
