# Outbound inbox and Telegram CRM playbook

A setup guide for two outbound channels that work together:

1. **Cold email infrastructure.** Lookalike sending domains, mailboxes, DNS authentication (SPF, DKIM, DMARC),
   warmup, a sequencer, deliverability monitoring, reply handling and attribution.
2. **Telegram outreach and CRM through ChainRM (now ChainBD).** Your Telegram chats, folders and contacts become a
   CRM with tags, companies, a pipeline, campaigns and an API, so a reply on email can continue on Telegram with the
   history in one place.

The guide includes reference scripts, a cron schedule, Claude Code skills and a day-one runbook. A person with admin
access to a DNS provider, a Google Workspace or Microsoft 365 tenant and a sequencer account can follow it cold.

Disclosure: ChainBD is built by the author of this playbook. Part A works with any CRM.

## Who it is for

- Sales and GTM teams at B2B companies (payments, fintech, crypto, SaaS) that sell to named people at companies.
- Teams whose buyers answer email, and whose deals then move to calls and Telegram.
- Operators who set up and run the sending infrastructure for a sales team.

It assumes you email named business contacts about a relevant offer, verify every address, and stop when asked.
It does not cover bulk consumer email, bought lists, or ways around spam filters or Telegram limits.

## How the parts connect

```mermaid
flowchart LR
  subgraph Email["Part A: cold email"]
    D["Lookalike domains<br/>getacme.com, tryacme.com<br/>301 to acme.com"] --> DNS["DNS auth<br/>MX, SPF, DKIM, DMARC"]
    DNS --> I["Mailboxes<br/>2 to 3 per domain<br/>real team members"]
    I --> W["Warmup<br/>14 to 21 days<br/>gate: 0 spam, 85%+ placement"]
    W --> S["Sequencer<br/>3 steps, plain text<br/>20 cold a day per inbox"]
    S --> R["Replies<br/>webhook + poll<br/>label and route"]
    M["Monitoring<br/>DKIM watch, DBL, SURBL<br/>bounce and reply kill switches"] -.-> S
    M -.-> DNS
  end
  subgraph CRM["Part B: ChainBD on Telegram"]
    C["Contacts, tags,<br/>companies, pipeline"]
    T["Telegram DMs<br/>queued, human-approved"]
    C --> T
    T --> C
  end
  R -- "positive reply:<br/>contact + tags + opportunity" --> C
  E["Events and warm intros"] --> C
  R -- "hot reply alert<br/>within minutes" --> P["Sales lead"]
  P --> T
```

## What results to expect

These ranges help you plan. Your list, offer and market decide the real numbers. Figures marked "one operator's
measured result" come from one B2B outbound program in 2025 and 2026; they are not benchmarks.

| Measure | Plan for | Source |
|---|---|---|
| Time from domain purchase to first cold send | 4 to 5 weeks (7 days domain age, 21 days warmup, ramp) | this playbook's gates |
| Cold sends per inbox per day after the ramp | 20 | this playbook's cap |
| Hard bounce rate with verified lists | under 2% | one operator's measured result: 1.7% of 8,935 people (to Nov 2026) |
| Gmail primary-inbox placement on seed tests | 70% to 90% | one operator's measured result: 72% to 74% over 86 seed mails per version (Nov to Dec 2026) |
| Human reply rate, cold email | 0.3% to 1.5% of people reached | one operator's measured result on 7,670 leads: 1.29% Google-hosted, 0.33% Microsoft 365-hosted, 0 of 139 behind security gateways (Nov 2026) |
| Out-of-office plus human replies | about 7 per 1,000 first emails | one operator's measured result, fleet level, 14 days (Dec 2026) |
| Telegram response, warm and relevant contacts | far higher than cold email | one operator's measured result: about 30% on a defined B2B list where the sender was known in the niche |
| Cost per 1,000 cold sends | $19 to $33 | [C3](docs/c3-pricing.md), prices read Nov to Dec 2026 |

Two patterns from the same program shaped this playbook: all 16 `.info` sending domains landed on the SURBL
blocklist while 1 of 9 `.com` domains did (Nov 2026), and replies from Microsoft 365-hosted companies ran at about a
quarter of the rate from Google-hosted ones.

## Doc map

| Part | Doc | What it covers |
|---|---|---|
| A | [A1. Sending domains](docs/a1-domains.md) | Lookalike domains, how many, registrar, age, redirects |
| A | [A2. DNS authentication](docs/a2-dns-auth.md) | SPF, DKIM, DMARC, MX, tracking domain, BIMI, `dig` checks |
| A | [A3. Inboxes](docs/a3-inboxes.md) | Google Workspace vs Microsoft 365 vs resellers, Admin SDK, 2-step verification, cost |
| A | [A4. Warmup](docs/a4-warmup.md) | Schedule, ramp table, the gate before cold traffic |
| A | [A5. Sequencer](docs/a5-sequencer.md) | Smartlead setup, caps, windows, spintax, plain text, unsubscribe; Instantly |
| A | [A6. Deliverability monitoring](docs/a6-deliverability-monitoring.md) | DKIM watch, blocklists, kill switches, Postmaster, rotation |
| A | [A7. Copy checklist](docs/a7-copy-checklist.md) | The 10-point cold email checklist and examples |
| A | [A8. Reply handling and attribution](docs/a8-reply-handling-and-attribution.md) | Reply labels, routing, UTM and click IDs, CRM sync |
| B | [B1. What ChainBD is](docs/b1-what-chainrm-is.md) | The Telegram CRM model and the FAQ bot pattern |
| B | [B2. ChainBD setup](docs/b2-setup.md) | Account, Telegram connection, API keys and scopes, limits |
| B | [B3. ChainBD API](docs/b3-api.md) | Endpoints, curl examples, response shapes, rate limits |
| B | [B4. Email to Telegram handoff](docs/b4-email-to-telegram-handoff.md) | Moving a reply or event contact into ChainBD |
| B | [B5. Telegram outreach rules](docs/b5-telegram-outreach-rules.md) | Who to message, volumes, removal, Telegram's terms |
| C | [C1. Automation and agents](docs/c1-automation-and-agents.md) | Cron on a small server, alerts, Claude Code agents with approval gates |
| C | [C2. Claude Code skills](docs/c2-claude-skills.md) | The five skills in `skills/` and how to install them |
| C | [C3. Pricing](docs/c3-pricing.md) | Vendor prices with read dates, 10- and 30-inbox fleet totals |
| C | [C4. Runbook](docs/c4-runbook.md) | Day-one steps, 14-day warmup calendar, weekly routine, troubleshooting |

## Repo layout

```text
.
├── README.md
├── docs/                 A1 to A8, B1 to B5, C1 to C4
├── reference/            starting-point scripts (dry run by default)
│   ├── .env.example      every env var, placeholders only
│   ├── dns_records.sh    MX, SPF, DMARC, DKIM through a DNS provider API
│   ├── health_check.sh   auth records plus Spamhaus DBL and SURBL
│   ├── provision_users.py  Google Workspace users through the Admin SDK
│   ├── connect_smartlead.py  connect mailboxes, warmup, daily caps
│   ├── dkim_watch.py     daily DKIM check with holds and alerts
│   ├── chainrm_client.py ChainBD API client with send guards
│   └── crontab.example   the daily and weekly schedule
└── skills/               Claude Code skills (SKILL.md templates)
```

## Quick start

1. Read [C4. Runbook](docs/c4-runbook.md) end to end. It lists every step in order with an owner.
2. Copy the env template outside the repo and fill it in:
   ```bash
   mkdir -p ~/.config/outbound-playbook
   cp reference/.env.example ~/.config/outbound-playbook/env
   chmod 600 ~/.config/outbound-playbook/env
   set -a; . ~/.config/outbound-playbook/env; set +a
   ```
3. Run each script without `--apply` first and read its output:
   ```bash
   reference/dns_records.sh getacme.com --provider google
   reference/health_check.sh getacme.com
   ```
4. Install the skills if you use Claude Code: `mkdir -p ~/.claude/skills && cp -R skills/* ~/.claude/skills/`.

## Safety defaults in this repo

- Every script prints its plan and changes nothing until you add `--apply` (or `--send` and a typed confirmation
  for a Telegram message).
- Secrets live in `~/.config/outbound-playbook/env` with mode 600. `.gitignore` blocks `.env`, CSV files,
  credential files, sessions, `state/` and `logs/`.
- Agents queue Telegram messages; a person approves each one in ChainBD. API keys cannot approve.
- Purchases (domains, seats, plans) are made by a person after an itemised cost table.

## License

MIT. See [LICENSE](LICENSE). Vendor prices and limits change; each figure carries the date it was read.
