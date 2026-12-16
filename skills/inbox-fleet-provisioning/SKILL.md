---
name: inbox-fleet-provisioning
description: Turn new sending domains into warmed, monitored inboxes that connect to the sequencer, from DNS records to the first health check.
---

# Inbox fleet provisioning

You get warmed inboxes that are ready for cold email, and your main domain stays out of the risk.

Buy and set up sending domains, create the inboxes, connect them to the sequencer and warm them up.

The scripts are in `reference/` of the playbook repo. Every script is a dry run until a person adds `--apply`.

## When to Use
- A team needs its first sending domains and inboxes, or more capacity.
- A domain is on Spamhaus DBL or fails placement again and again. Replace it with a spare.
- Trigger phrases: "set up sending domains", "add inboxes", "new mailbox fleet", "replace a burned domain", "connect inboxes to Smartlead", "start warmup".

## Quick Reference
| Item | Value |
|---|---|
| Domains | .com only, close to the main domain (`getacme.com`, `tryacme.com`, `acmehq.com`) |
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
1. Count what you need. Inboxes = planned cold sends a day / 20. Domains = inboxes / 3, rounded up, plus 1 spare per 4.
2. Make an itemised cost table from `docs/c3-pricing.md`. Stop and ask the budget owner.
3. A person buys the domains and seats. The agent never buys.
4. At the registrar (person): WHOIS privacy and auto-renew on, no add-ons, a 301 redirect to the main site.
5. Run `dns_records.sh <domain>`, then run it with `--apply`.
   Expected: one MX, one SPF, one DMARC line per domain, then "NOTE: DKIM not set".
6. Wait 7 days with DNS set before warmup starts (domain age).
7. Create the users with a dry run, then with `--apply`. On a new domain, the first run adds the domain and stops.
8. Publish the verification TXT record that Google shows. When it resolves, run the script again.
   Expected: `created jordan@getacme.com` per user and a mode-600 temporary password file outside the repo.
9. Person: in Admin console > Apps > Google Workspace > Gmail > Authenticate email, generate a 2048-bit DKIM key.
10. Publish it with `dns_records.sh <domain> --dkim '<value>' --apply`. Then click "Start authentication".
11. Each inbox owner signs in, sets a password and turns on 2-step verification.
12. Connect each inbox to Smartlead by OAuth (preferred), or by app password through `connect_smartlead.py add`
    (it prompts; never put the password on the command line). Set the cold cap to 0.
13. Turn on warmup for each inbox with the Quick Reference settings.
14. Add the domain to Google Postmaster Tools and to `DOMAINS_FILE` for the daily checks.
15. Run `health_check.sh <domain>`. Expected: MX, SPF, DMARC, DKIM ok; DBL and SURBL clean; exit 0.
16. On day 14 to 21, check warmup (0 spam) and seed placement (85%+ for 7 days).
17. Then raise the cap to 5 with `connect_smartlead.py cap --max-per-day 5 --apply` and attach the inbox to a campaign.

## Pitfalls
- App passwords need 2-step verification. The login password never goes into the sequencer.
- A second SPF record breaks SPF. Merge into one `v=spf1` record.
- Google cannot create users on an unverified secondary domain. Publish the verification TXT first.
- Keep the main domain and other brand domains out of the fleet. A listing there hits company mail.
- Cheap TLDs attract listings (one operator saw all 16 .info sending domains listed on SURBL). Buy .com.
- Every sender is a real team member. Invented personas can break marketing law.
- Microsoft 365: connect through OAuth. Keep tenant security defaults and MFA on.

## Verification
- `reference/health_check.sh <every new domain>` exits 0.
- `python3 reference/connect_smartlead.py list` shows each new inbox with `warmup=ACTIVE` and `cap=0` until the gate.
- `git status` shows no password, key or temporary-password file, and `.gitignore` covers `*creds*`.
