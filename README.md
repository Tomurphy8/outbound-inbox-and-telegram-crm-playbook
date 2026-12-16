# Outbound inbox and Telegram CRM playbook

Your team gets cold email that keeps your company's own domain safe, and one place to track every deal that moves to Telegram.

The setup sends cold email from separate domains at a safe daily volume, then moves each person who replies into a Telegram CRM.

Disclosure: the author of this playbook builds ChainBD (formerly ChainRM), the Telegram CRM in part B. Part A works with any CRM.

## How it works

1. Buy a few extra domains that look like yours, such as `getacme.com` for `acme.com`. These sending domains carry all cold email.
2. Create 2 or 3 inboxes on each sending domain, one per real person on the team.
3. Prove to Gmail and Outlook that the mail is really from you.
4. Send a little more each day for 2 to 3 weeks, so each new inbox builds a good history.
5. Send the campaign under a safe daily cap of 20 cold emails per inbox.
6. Check every domain each day, and stop sending when a check fails.
7. Move people who reply into the Telegram CRM, and answer them within 30 minutes.

Plan 4 to 5 weeks from the domain purchase to the first cold email.

```mermaid
flowchart LR
  subgraph Email["Part A: cold email"]
    D["Sending domains"] --> DNS["Proof that<br/>mail is from you"]
    DNS --> I["Inboxes<br/>2 to 3 per domain"]
    I --> W["Warmup<br/>2 to 3 weeks"]
    W --> S["Campaign<br/>20 a day per inbox"]
    S --> R["Replies"]
    M["Daily checks"] -.-> S
    M -.-> DNS
  end
  subgraph CRM["Part B: Telegram CRM"]
    C["Contacts and deals"]
    T["Telegram messages<br/>a person approves each"]
    C --> T
    T --> C
  end
  R -- "interested reply" --> C
  E["Events and intros"] --> C
  R -- "alert within minutes" --> P["Sales lead"]
  P --> T
```

## What it costs

- 10 inboxes: about $84 to $133 a month, or about $19 to $30 per 1,000 emails.
- 30 inboxes: about $287 to $434 a month, or about $22 to $33 per 1,000 emails.
- In month 1 you pay $160.24 to $585.72 and send almost no cold email (warmup).

Low figures use an inbox reseller. High figures use your own Google Workspace. Prices: [C3](docs/c3-pricing.md), read Nov to Dec 2026.

## Who it is for

This guide is for B2B sales teams (payments, fintech, crypto, SaaS) that email named people at companies. Verify every address and apply every removal request. The guide does not cover bulk consumer email, bought lists, or ways around spam filters or Telegram limits.

## Where to start

| If you want to... | Read |
|---|---|
| Follow every step in order | [C4. Runbook](docs/c4-runbook.md) |
| Know the cost before you buy | [C3. Pricing](docs/c3-pricing.md) |
| Plan with real numbers | [C4. Planning figures](docs/c4-runbook.md#planning-figures) |
| Set up sending domains and inboxes | [A1. Sending domains](docs/a1-domains.md), [A2. DNS records](docs/a2-dns-auth.md), [A3. Inboxes](docs/a3-inboxes.md) |
| Start sending safely | [A4. Warmup](docs/a4-warmup.md), [A5. Sequencer](docs/a5-sequencer.md), [A7. Copy checklist](docs/a7-copy-checklist.md) |
| Keep mail out of spam | [A6. Deliverability monitoring](docs/a6-deliverability-monitoring.md) |
| Handle replies and track results | [A8. Replies and attribution](docs/a8-reply-handling-and-attribution.md) |
| Track Telegram deals | [B1. What ChainBD is](docs/b1-what-chainrm-is.md), [B2. ChainBD setup](docs/b2-setup.md) |
| Move an email reply to Telegram | [B4. Email to Telegram](docs/b4-email-to-telegram-handoff.md), [B5. Telegram rules](docs/b5-telegram-outreach-rules.md) |
| Connect scripts to the CRM | [B3. ChainBD API](docs/b3-api.md), [C1. Automation and agents](docs/c1-automation-and-agents.md) |
| Run the scripts safely | [C1. Safe defaults](docs/c1-automation-and-agents.md#repo-files-and-safe-defaults) |
| Use the Claude Code skills | [C2. Claude Code skills](docs/c2-claude-skills.md) |

## License

MIT. See [LICENSE](LICENSE). Each vendor price and limit carries the date it was read.
