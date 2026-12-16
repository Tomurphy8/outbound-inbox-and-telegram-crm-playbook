# C3. Pricing

You know what a 10-inbox or 30-inbox fleet costs each month, per 1,000 sends, and in month 1.

Price each item, add the fleet totals, and follow the buying order.

## Unit prices

Prices are in US dollars before tax, with the date each was read. Check each vendor page before buying.

### Domains and inboxes

| Item | Price | Source |
|---|---|---|
| `.com` domain at Porkbun | $11.81 a year, same at renewal | read 19 Nov 2026 |
| Google Workspace Business Starter, flexible | $8.40 per user a month | read 16 Nov 2026 |
| Google Workspace Business Starter, annual | $7.00 per user a month, 12-month commitment | read 16 Nov 2026 |
| Microsoft Exchange Online Plan 1 | about $4 per user a month | read 2026 (source note) |
| Microsoft 365 Business Basic | about $6 per user a month | read 2026 (source note) |
| Inbox reseller, Google-based, provider-managed DNS and setup | $3.25 to $3.50 per inbox a month | read 19 Nov 2026 |

- Buy `.com` only. One operator's measured result: all 16 `.info` sending domains landed on SURBL, against 1 of 9 `.com` domains (16 Nov 2026).
- Resellers cost less per inbox and do the DNS. You lose control of the tenant and depend on the reseller staying in business ([A3](a3-inboxes.md)).

### Sequencer

Smartlead (read 16 Dec 2026, monthly billing). Every plan includes unlimited inboxes and warmup.

| Plan | Monthly | Annual billing (per month) | Contacts stored | Sends a month |
|---|---|---|---|---|
| Base | $39 | $32 | 2,000 | 6,000 |
| Pro | $94 | $78 | 30,000 | 90,000 |
| Smart | $174 | check page | Unlimited | 150,000 |
| Prime | $379 | check page | Unlimited | 500,000 |

Instantly Outreach Growth (read 16 Dec 2026) costs $47 a month. It includes unlimited email accounts and warmup, 1,000 uploaded contacts and 5,000 emails a month.

At 1,500 new contacts a month, the 2,000 stored contacts on Base fill in about 6 weeks. Then move to Pro, or archive finished leads before you delete them. Deletion in the sequencer is permanent.

### Verification and testing

| Item | Price | Source |
|---|---|---|
| MillionVerifier | $39 per 10,000 checks ($0.0039 each) | read Dec 2026 |
| OmniVerifier | $31 per 10,000 checks | read Dec 2026 |
| GlockApps placement tests | Free $0, Essential $59, Growth $99, Enterprise $129 a month | read 16 Dec 2026 |

### ChainBD

Public pricing at trychainrm.com (read 16 Dec 2026):

| Plan | Price | Includes |
|---|---|---|
| Free | $0 | 30 contacts, 30 companies, 2 active campaigns, 5 pipeline deals, 5 tags, 20 bulk messages a day |
| Pro | $29 a month | Unlimited contacts, companies, campaigns, deals and tags; multi-step sequences with follow-ups and scheduling; AI Task Manager; activity history; CSV export. 7-day free trial, no card |
| Desk | $99 a month | Everything in Pro, plus multiple sending accounts with health tracking (one account per real team member), the agent API workspace with the approval gate, priority support |

### Free tools

| Tool | Use |
|---|---|
| Google Postmaster Tools | Domain reputation, spam rate and authentication results for Gmail |
| `dig` | Check every DNS record ([A2](a2-dns-auth.md)) |
| DMARC aggregate reports (`rua`) to an address you read | See who sends as your domain and whether it passes |
| Spamhaus DBL and SURBL DNS lookups | Blocklist status (use your own resolver; public resolvers are often refused) |
| Microsoft SNDS | Sending IP data for Outlook.com, if you own sending IPs |
| GlockApps free tier | A few placement tests a month |
| Reference scripts in this repo | DNS, health checks, DKIM watch, CRM client |

## Fleet totals

Assumptions:

- A daily cap of 20 cold sends per inbox, and 22 working days a month.
- 3-step sequences, so about one new contact per 3 sends.
- Verification for every new contact at $0.0039.
- Domains are paid a year ahead and spread over 12 months.

Workspace means your own Google Workspace tenant, flexible plan. Reseller means Google-based inboxes at $3.50.

### 10-inbox fleet (4 domains)

| Item | Workspace | Reseller |
|---|---|---|
| Domains: 4 x $11.81 a year | $3.94 a month | $3.94 a month |
| Inboxes: 10 | $84.00 | $35.00 |
| Smartlead Base | $39.00 | $39.00 |
| Verifier, about 1,500 new contacts | about $6 | about $6 |
| **Monthly run rate** | **about $133** | **about $84** |
| Capacity: 10 x 20 x 22 | 4,400 sends | 4,400 sends |
| **Cost per 1,000 sends** | **about $30** | **about $19** |
| Optional: GlockApps Essential | +$59 | +$59 |
| Optional: ChainBD Pro | +$29 | +$29 |

### 30-inbox fleet (10 live domains plus 2 spares)

| Item | Workspace | Reseller |
|---|---|---|
| Domains: 12 x $11.81 a year | $11.81 a month | $11.81 a month |
| Inboxes: 30 | $252.00 | $105.00 |
| Smartlead Pro | $94.00 | $94.00 |
| Verifier, about 4,400 new contacts | about $17 | about $17 |
| GlockApps Essential | $59.00 | $59.00 |
| **Monthly run rate** | **about $434** | **about $287** |
| Capacity: 30 x 20 x 22 | 13,200 sends | 13,200 sends |
| **Cost per 1,000 sends** | **about $33** | **about $22** |
| Optional: ChainBD Pro | +$29 | +$29 |

The 2 spare domains age with DNS set. When a live domain retires, add 2 to 3 inboxes to a spare (about $8.40 each on Workspace) and warm them up.

### Month-1 cash

Month 1 pays for everything, including a full year of domains, during about 3 weeks of warmup ([A4](a4-warmup.md)).

| Item | 10 inboxes, Workspace | 10 inboxes, Reseller | 30 inboxes, Workspace | 30 inboxes, Reseller |
|---|---|---|---|---|
| Domains, full year | $47.24 | $47.24 | $141.72 | $141.72 |
| Inboxes, month 1 | $84.00 | $35.00 | $252.00 | $105.00 |
| Smartlead, month 1 | $39.00 | $39.00 | $94.00 | $94.00 |
| Verifier pack (10,000 checks) | $39.00 | $39.00 | $39.00 | $39.00 |
| GlockApps Essential | optional | optional | $59.00 | $59.00 |
| **Month-1 cash** | **$209.24** | **$160.24** | **$585.72** | **$438.72** |
| Cold sends in month 1 | 0 to a few hundred | 0 to a few hundred | 0 to a few hundred | 0 to a few hundred |

From month 2, after the cold ramp ([A4](a4-warmup.md)), cost per 1,000 sends reaches the run rate.

## Sensitivity: the daily cap

Costs stay fixed, so the daily cap sets cost per 1,000 sends.

| Cap per inbox per day | 10 inboxes: sends a month | Per 1,000 (Workspace / Reseller) | 30 inboxes: sends a month | Per 1,000 (Workspace / Reseller) |
|---|---|---|---|---|
| 15 | 3,300 | about $40 / $25 | 9,900 | about $44 / $29 |
| 20 (this guide) | 4,400 | about $30 / $19 | 13,200 | about $33 / $22 |
| 25 | 5,500 | about $24 / $15 | 16,500 | about $26 / $17 |

A higher cap raises risk per domain. A burned domain costs a year of the domain, its seats during a new warmup, and lost weeks. Start at 15 to 20, and raise the cap only after 4 weeks of clean health checks ([A6](a6-deliverability-monitoring.md)).

## What to buy first

1. Domains (age 7+ days before warmup).
2. Inboxes and the sequencer plan.
3. A verifier pack.
4. Placement tests once the fleet passes 10 inboxes.
5. ChainBD Pro when Telegram deals need a pipeline and sequences.

A person places every order from an agent's itemised cost table ([C1](c1-automation-and-agents.md)).

Next: [C4. Runbook](c4-runbook.md)
