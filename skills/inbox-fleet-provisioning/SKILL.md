---
name: inbox-fleet-provisioning
description: Set up cold-email sending domains and mailboxes end to end: lookalike domains, MX, SPF, DKIM and DMARC records, Google Workspace users through the Admin SDK, 2-step verification and app passwords or OAuth, the Smartlead connection, warmup settings and the first health check. Use for "set up sending domains", "add inboxes", "new mailbox fleet", "replace a burned domain", "connect inboxes to Smartlead", "start warmup".
---

# Inbox fleet provisioning

Turn a new lookalike domain into warmed, monitored mailboxes connected to the sequencer. The scripts live in
`reference/` of the playbook repo. Every script is a dry run until a person adds `--apply`.

## When to Use
- A team needs its first sending domains and mailboxes.
- The fleet needs more capacity (more domains and inboxes).
- A domain is listed on Spamhaus DBL or keeps failing placement and must be replaced by a spare.

## Quick Reference
| Item | Value |
|---|---|
| Domains | .com only, lookalikes of the main brand (`getacme.com`, `tryacme.com`, `acmehq.com`) |
| Inboxes per domain | 2 to 3, each owned by a real team member |
| Spares | 1 warmed spare domain per 4 live domains |
| Domain age before warmup | 7+ days with DNS set |
| Warmup | start 5 a day, ramp +2 a day, plateau 20 to 35, reply rate 35% |
| Gate | 14 days minimum, 21 days for full allocation, 0 warmup spam, seed placement 85%+ for 7 days |
| Cold ramp after the gate | 5, then 10, then 15, then 20 a day per inbox (one step a week) |
| Config | `~/.config/outbound-playbook/env` (chmod 600), template `reference/.env.example` |
| Docs | `docs/a1-domains.md` to `docs/a5-sequencer.md`, cost tables in `docs/c3-pricing.md` |

Commands (from the repo root, after `set -a; . ~/.config/outbound-playbook/env; set +a`):
```bash
reference/dns_records.sh getacme.com --provider google                  # print the records
reference/dns_records.sh getacme.com --provider google --apply          # write MX, SPF, DMARC
python3 reference/provision_users.py --domain getacme.com --users "jordan:lee,casey:park"
python3 reference/provision_users.py --domain getacme.com --users "jordan:lee,casey:park" --apply
reference/dns_records.sh getacme.com --dkim 'v=DKIM1; k=rsa; p=<key>' --apply
python3 reference/connect_smartlead.py add --email jordan@getacme.com --name "Jordan Lee" --max-per-day 0 --apply
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com --per-day 30 --rampup 2 --reply-rate 35 --apply
reference/health_check.sh getacme.com
```

## Procedure
1. Count what you need: inboxes = planned cold sends a day / 20. Domains = inboxes / 3, rounded up, plus 1 spare per 4.
2. Build an itemised cost table (domains a year, seats a month, sequencer plan, verifier, placement tests) from
   `docs/c3-pricing.md`. Stop and ask the budget owner. A person buys the domains and seats; the agent never buys.
3. At the registrar (person): WHOIS privacy on, auto-renew on, no add-ons. Set a 301 redirect to the main site.
4. Write the DNS records. Run `dns_records.sh <domain>` first and show the output; then run it with `--apply`.
   Expected: one MX, one SPF, one DMARC line per domain, then "NOTE: DKIM not set".
5. Wait 7 days with DNS set before warmup starts (domain age).
6. Create the users: dry run, then `--apply`. On the first run for a new domain the script adds it to the org and
   stops: publish the verification TXT record Google shows, wait for it to resolve, run again.
   Expected: `created jordan@getacme.com` per user and a mode-600 temporary password file outside the repo.
7. Person: Admin console > Apps > Google Workspace > Gmail > Authenticate email > generate a 2048-bit DKIM key for the
   domain. Publish it with `dns_records.sh <domain> --dkim '<value>' --apply`, then click "Start authentication".
8. Each mailbox owner signs in, sets a password, turns on 2-step verification. Connect the mailbox to Smartlead with
   the OAuth button (preferred) or an app password through `connect_smartlead.py add` (it prompts; never pass the
   password on the command line). Cold cap 0.
9. Turn on warmup for each mailbox with the Quick Reference settings.
10. Add the domain to Google Postmaster Tools and to `DOMAINS_FILE` so the daily checks pick it up.
11. Run `health_check.sh <domain>`. Expected: MX, SPF, DMARC, DKIM ok; DBL and SURBL clean; exit 0.
12. Day 14 to 21: read warmup stats (0 spam) and seed placement (85%+ for 7 days). Only then raise the cap to 5 with
    `connect_smartlead.py cap --max-per-day 5 --apply` and attach the inbox to a campaign.

## Pitfalls
- App passwords exist only after 2-step verification is on. The login password never goes into the sequencer.
- A second SPF record breaks SPF for the whole domain. Merge into one `v=spf1` record.
- Users cannot be created on an unverified secondary domain. Publish the verification TXT first.
- The main brand domain and owned brand-adjacent domains never join the fleet. A listing there hits company mail.
- Cheap TLDs attract blocklist listings (one operator saw all 16 .info sending domains listed on SURBL). Buy .com.
- Invented sender personas mislead readers and can breach marketing law in some markets. Every sender is a real team member.
- Microsoft 365: connect through OAuth and keep tenant security defaults and MFA on.

## Verification
- `reference/health_check.sh <every new domain>` exits 0.
- `python3 reference/connect_smartlead.py list` shows each new mailbox with `warmup=ACTIVE` and `cap=0` until the gate.
- No password, key or temporary-password file is inside the repo: `git status` shows none, and `.gitignore` covers `*creds*`.
