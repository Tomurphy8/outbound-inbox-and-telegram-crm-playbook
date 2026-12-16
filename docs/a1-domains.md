# A1. Sending domains

Your main domain stays out of spam, because cold email goes out from separate sending domains.

Buy 1 sending domain per 2 to 3 inboxes, point it at your main site, and age it 7 days.

In this doc:

- [Why you need sending domains](#why-you-need-sending-domains)
- [How many domains](#how-many-domains)
- [Buying: step by step](#buying-step-by-step)
- [Domain age](#domain-age)
- [What the domain shows in a browser](#what-the-domain-shows-in-a-browser)
- [Fleet sheet](#fleet-sheet)

## Why you need sending domains

A sending domain looks like yours (`getacme.com`, `tryacme.com`) and sends only cold email. Your main domain (`acme.com`) sends everything else.

Email providers (Gmail, Outlook, Yahoo) score each message partly on the reputation of the `From` domain. Spam reports, bounces and spam traps from cold email lower that reputation. On your main domain, a bad week can push invoices, password resets, support and the CEO's mail into spam.

| Mail type | Domain | Why |
|---|---|---|
| Customer mail, invoices, support, 1:1 mail to named accounts | `acme.com` | Reputation must stay clean |
| Automated cold sequences | `getacme.com`, `tryacme.com`, `acmehq.com`, `meetacme.com` | Reputation can be rebuilt or replaced |
| Product or transactional mail (receipts, login links) | `acme.com` or a subdomain like `mail.acme.com` | Keep it apart from cold mail |

The sending domain carries your brand and redirects to your real site, and the signature names your real company. The reader knows who sent the email.

1. Never add the main domain to the sending fleet.
2. Never add other domains you depend on, such as a product domain or a domain held for a rebrand.
3. Email your most important named accounts by hand from the main domain, or not at all. Put them in no automated sequence.

## Naming patterns

Use a short prefix or suffix that a reader connects to your brand at a glance.

| Pattern | Example | Notes |
|---|---|---|
| get + brand | `getacme.com` | Most common |
| try + brand | `tryacme.com` | Common for product companies |
| brand + hq | `acmehq.com` | Reads like a company domain |
| meet + brand | `meetacme.com` | Fits a meeting-led offer |
| brand + team | `acmeteam.com` | Use when the above are taken |
| hello / hi + brand | `helloacme.com` | Use when the above are taken |

Avoid these names:

- Hyphens and digits (`acme-sales1.com`). They look like throwaway domains.
- Spam words (`acmedeals.com`, `acmefree.com`).
- Misspellings of your brand. They look like phishing.
- Another company's brand. That is impersonation.

## Which top-level domain

Buy `.com` only. Filters and blocklists rate cheap top-level domains such as `.info`, `.xyz`, `.top` and `.click` poorly.

One operator's measured result (16 Nov 2026): SURBL listed all 16 of its `.info` sending domains and 1 of its 9 `.com` domains. The `.info` domains then rested at 2 emails a day each while replacements warmed up.

If a `.com` name is taken, try another prefix. Country domains (`.co.uk`, `.de`) are fine for a market in that country, but they cost more and some registrars add rules.

## How many domains

| Ratio | Value |
|---|---|
| Inboxes per domain | 2 to 3 (3 max) |
| Domains per live inbox | 1 per 2 to 3 inboxes |
| Spare warmed domains | 1 per 4 live domains |

A spare domain has DNS, inboxes and warmup running, but sends no cold mail. When a live domain gets listed or its placement drops, the spare replaces it the same day.

| Fleet | Live domains | Spare domains | Total to buy |
|---|---|---|---|
| 6 inboxes | 2 to 3 | 1 | 3 to 4 |
| 10 inboxes | 4 | 1 | 5 |
| 30 inboxes | 10 | 2 to 3 | 12 to 13 |

Blocklists and reputation scores apply to a whole domain. If one domain holds half the fleet, one listing removes half your capacity.

## Choosing a registrar

The registrar sells the domain, and the DNS host serves its records. Check these points before you buy:

| Criterion | Why it matters |
|---|---|
| DNS API | You set 5 to 8 records per domain. With 10+ domains, an API saves hours and typing errors. `reference/dns_records.sh` calls a DNS API. |
| Free WHOIS privacy | Keeps the owner's home address and phone out of public WHOIS. |
| Flat renewal price | Some registrars charge 3x to renew. Check the renewal price. |
| Spend limits on API keys | A cap (for example $100 a month by default) stops a script bug from buying 50 domains. |
| Separate API keys per use | One key for DNS edits. A person clicks "buy" in the web cart. |
| No forced add-ons | Refuse email hosting, site builders and "protection" bundles. |

Price reference: a `.com` at Porkbun costs $11.81 a year, and the same at renewal (read 19 Nov 2026; check the vendor page). Cloudflare Registrar (at-cost pricing) and Namecheap also have DNS APIs.

## Buying: step by step

1. List 1.5x the names you need, because some names are taken.
2. Check availability in the registrar's search. Remove any name marked "premium".
3. Put the names in the cart. A person approves the total and clicks buy. Scripts and agents never buy domains.
4. At checkout, turn on WHOIS privacy and auto-renew. Turn off every add-on.
5. Record each domain, purchase date and order number in the private fleet sheet.
6. Set the DNS records the same day (see [A2](a2-dns-auth.md)). The domain age that filters count starts with working DNS.

## Domain age

Filters do not trust mail from a domain registered yesterday.

1. Set DNS (MX, SPF, DMARC, and the site redirect) on day 0.
2. Wait 7 days or more before any inbox on the domain starts warmup.
3. Warm up the inboxes for 14 to 21 days (see [A4](a4-warmup.md)).
4. Start cold sends at low volume after the warmup gate.

A domain bought today sends its first cold email in about 4 weeks, so buy domains a month early. Early purchase costs only the registration fee.

Track age with RDAP, the modern WHOIS:

```bash
curl -s https://rdap.verisign.com/com/v1/domain/getacme.com \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print([e["eventDate"] for e in d["events"] if e["eventAction"]=="registration"])'
```

## What the domain shows in a browser

Readers type the sending domain into a browser, and some filters fetch it. Start with a 301 redirect. Move to a one-page site if your own placement tests show a gap.

| Option | Setup | Pros | Cons |
|---|---|---|---|
| 301 redirect to `https://acme.com` | Registrar forwarding or a DNS host rule | Free, no upkeep | No content of its own |
| One-page site | Company name, one line on what you do, a link to `acme.com`, a contact address | Own content | Hosting and HTTPS upkeep |

One operator's measured result predates a side-by-side test (10 to 23 Nov 2026). Its later one-page-site domains placed 44 of 50 seed emails (88%) in the Gmail primary inbox. The redirect group placed 36 of 43 (84%). The gap is not significant.

- Serve HTTPS. A domain that shows an error looks abandoned.
- Use a permanent (301) redirect, never a temporary (302) one.
- Remove the registrar's parking page with ads.

## Keep sending domains out of the email body

Filters check every domain in the body and links against blocklists such as SURBL.

1. Put no link to the sending domain in the body or signature.
2. Put no link at all in step 1 (see [A7](a7-copy-checklist.md)).
3. Host no signature image on the sending domain.
4. Turn off open and click tracking. If you need tracking, use a custom tracking domain (see [A2](a2-dns-auth.md)).

Spam reports and spam-trap hits carry the `From` domain, so one operator's domains got listed with no links in the body. Verify every list and keep volume per inbox low.

## Fleet sheet

Keep one private sheet for the fleet, outside every repo (`.gitignore` blocks it as `state/`). Use one row per domain:

| Column | Example |
|---|---|
| Domain | `getacme.com` |
| Registered | 2026-12-01 |
| DNS host | registrar name |
| DNS set | 2026-12-01 |
| Redirect | 301 to `https://acme.com` |
| Inboxes | 3 |
| Warmup start | 2026-12-08 |
| Status | warming / live / spare / resting / retired |
| Last health check | 2026-12-15, clean |

| Status | Meaning | Cold sends |
|---|---|---|
| warming | Inside the 21-day warmup | 0 |
| live | Passed the gate | Up to the cap |
| spare | Warmed, held in reserve | 0 |
| resting | Listed or low placement | 0 to 2 a day, follow-ups only |
| retired | Not coming back | 0; keep the registration for a year so nobody else takes the name |

## Checklist

- [ ] Brand-pattern names; no hyphens, digits or misspellings
- [ ] `.com` only
- [ ] 1 domain per 2 to 3 inboxes, plus 1 spare per 4 live domains
- [ ] WHOIS privacy on, auto-renew on, no add-ons
- [ ] DNS set on day 0, warmup starts day 7 or later
- [ ] 301 redirect to the main site over HTTPS
- [ ] Main domain not in the fleet
- [ ] Fleet sheet updated

Next: [A2. DNS authentication](a2-dns-auth.md)
