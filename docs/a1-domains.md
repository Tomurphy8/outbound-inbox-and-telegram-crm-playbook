# A1. Sending domains

This doc tells you which domains to buy for cold email, how many, where to buy them, and what to do with them before the first inbox exists.

## Why cold email goes out from lookalike domains

Mailbox providers (Gmail, Outlook, Yahoo) score every message partly on the reputation of the domain in the `From` address. Cold email carries more risk than normal mail: some people mark it as spam, some addresses bounce, and a list can hold spam traps. Each of these events lowers the reputation of the sending domain.

If you send cold email from your main domain (`acme.com`), that risk lands on the domain that also carries your invoices, password resets, customer support and the CEO's mail. A bad week of cold email can push those messages into spam too.

A lookalike domain (`getacme.com`, `tryacme.com`) separates the risk:

| Mail type | Domain | Why |
|---|---|---|
| Customer mail, invoices, support, 1:1 mail to named accounts | `acme.com` | Reputation must stay clean |
| Automated cold sequences | `getacme.com`, `tryacme.com`, `acmehq.com`, `meetacme.com` | Reputation can be rebuilt or replaced |
| Product or transactional mail (receipts, login links) | `acme.com` or a subdomain like `mail.acme.com` | Keep it apart from cold mail |

The lookalike domain carries your brand, redirects to your real site, and the signature names your real company, so the reader always knows who sent the email.

Rules that follow from this:

1. Never add the main brand domain to a cold sending fleet.
2. Never add other domains you depend on (a product domain, a domain held in reserve for a rebrand) to the fleet.
3. Send 1:1 mail to your most important named accounts by hand from the main domain, or not at all. They do not get automated sequences.

## Naming patterns

Pick names a reader connects to your brand at a glance. Short prefixes and suffixes work best.

| Pattern | Example | Notes |
|---|---|---|
| get + brand | `getacme.com` | Most common, reads naturally |
| try + brand | `tryacme.com` | Common for product companies |
| brand + hq | `acmehq.com` | Reads like a company domain |
| meet + brand | `meetacme.com` | Fits a meeting-led offer |
| brand + team | `acmeteam.com` | Use when the above are taken |
| hello / hi + brand | `helloacme.com` | Use when the above are taken |

Avoid:

- Hyphens and digits (`acme-sales1.com`). They read as throwaway domains.
- Words that look like spam (`acmedeals.com`, `acmefree.com`).
- Misspellings of your brand. They look like phishing.
- Names that copy another company's brand. That is impersonation.

## Which top-level domain

Buy `.com` only.

Cheap top-level domains such as `.info`, `.xyz`, `.top` and `.click` carry a poor reputation with filters and blocklists. One operator's measured result (16 Nov 2026): all 16 of its `.info` sending domains landed on the SURBL blocklist, against 1 of its 9 `.com` domains at the same check. The `.info` domains then had to rest at 2 emails a day each while replacements warmed up.

If the `.com` names you want are taken, use another prefix before you use another top-level domain. Country domains (`.co.uk`, `.de`) are fine when your market is in that country, but they cost more and some registrars have extra rules.

## How many domains

Use these ratios:

| Ratio | Value |
|---|---|
| Inboxes per domain | 2 to 3 (3 max) |
| Domains per live inbox | 1 per 2 to 3 inboxes |
| Spare warmed domains | 1 per 4 live domains |

A spare domain has DNS, inboxes and warmup running, but sends no cold mail. When a live domain gets listed or its placement drops, the spare takes its place the same day.

Worked examples:

| Fleet | Live domains | Spare domains | Total to buy |
|---|---|---|---|
| 6 inboxes | 2 to 3 | 1 | 3 to 4 |
| 10 inboxes | 4 | 1 | 5 |
| 30 inboxes | 10 | 2 to 3 | 12 to 13 |

Why not 10 inboxes on one domain: a domain is the unit that gets listed and the unit that gets a reputation score. If one domain holds half the fleet, one listing takes half your capacity. Small groups of inboxes spread that risk.

## Choosing a registrar

The registrar sells the domain. The DNS host serves its records. Often they are the same company. Check these points before you buy:

| Criterion | Why it matters |
|---|---|
| DNS API | You set 5 to 8 records per domain. With 10+ domains, an API saves hours and removes typing errors. The reference script `reference/dns_records.sh` calls a DNS API. |
| Free WHOIS privacy | Keeps the owner's home address and phone out of public WHOIS. |
| Flat renewal price | Some registrars sell year one cheap and charge 3x to renew. Check the renewal price, not the first-year price. |
| Spend limits on API keys | A registrar that caps what an API key can spend (for example $100 a month by default) stops a script bug from buying 50 domains. |
| Separate API keys per use | Use one key for DNS edits and keep purchases in the web cart where a person clicks "buy". |
| No forced add-ons | Turn down email hosting, site builders and "protection" bundles. |

Price reference: a `.com` at Porkbun costs $11.81 a year, the same at renewal (read 19 Nov 2026; check the vendor page). Other registrars with DNS APIs include Cloudflare Registrar (at-cost pricing) and Namecheap.

## Buying: step by step

1. List 1.5x the names you need. Some will be taken.
2. Check availability in the registrar's search. Drop any name marked "premium".
3. Put the names in the cart. A person approves the total and clicks buy. Scripts and agents never buy domains.
4. At checkout, turn on WHOIS privacy and auto-renew. Turn off every add-on.
5. Record each domain, the purchase date and the order number in your fleet sheet (a private file, never in a repo).
6. Set the DNS records the same day (see [A2](a2-dns-auth.md)). The age clock that matters to filters starts when the domain has working DNS.

## Domain age

New domains carry no reputation. Filters treat mail from a domain registered yesterday with suspicion.

1. Set DNS (MX, SPF, DMARC, and the site redirect) on day 0.
2. Wait 7 days or more before any inbox on the domain starts warmup.
3. Warm up the inboxes for 14 to 21 days (see [A4](a4-warmup.md)).
4. Start cold sends at low volume after the warmup gate.

So a domain bought today sends its first cold email in about 4 weeks. Plan purchases a month ahead of the capacity you need. Buying domains early and letting them age costs only the registration fee.

Track age with RDAP, the modern WHOIS. Example:

```bash
curl -s https://rdap.verisign.com/com/v1/domain/getacme.com \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print([e["eventDate"] for e in d["events"] if e["eventAction"]=="registration"])'
```

## What the domain shows in a browser

People who get your email often type the sending domain into a browser, or a filter fetches it. The domain must resolve to something real.

Two options:

| Option | Setup | Pros | Cons |
|---|---|---|---|
| 301 redirect to `https://acme.com` | Registrar URL forwarding, or a small redirect rule at the DNS host | Free, no upkeep, the reader lands on the real site | The domain has no content of its own |
| One-page site | A static page on the domain: company name, one line on what you do, a link to `acme.com`, a contact address | The domain has its own content | Hosting and HTTPS to maintain |

One operator's measured result: before a side-by-side test started (10 to 23 Nov 2026), the domains that later got a one-page site placed 44 of 50 seed emails (88%) in the Gmail primary inbox, and the redirect group placed 36 of 43 (84%). The gap is not significant. Start with the 301 redirect. Move to a one-page site if your own placement tests show a gap.

Either way:

- Serve HTTPS. A domain that errors in a browser looks abandoned.
- Use a permanent (301) redirect, not a temporary (302) one.
- Do not leave the registrar's parking page with ads.

## Keep sending domains out of the email body

Filters look up every domain in the message body and links against blocklists such as SURBL. Keep the body clean:

1. No link to the sending domain in the body or signature.
2. No link at all in step 1 (see [A7](a7-copy-checklist.md)).
3. No signature image hosted on the sending domain.
4. If you use open or click tracking, use a custom tracking domain (see [A2](a2-dns-auth.md)). Better: turn tracking off.

One operator found that listings came even with no links in the body: spam reports and spam-trap hits carry the `From` domain. Clean lists and low volume per inbox matter more than any body rule.

## Fleet sheet

Keep one private sheet for the fleet (outside any repo; it is in `.gitignore` patterns as `state/`). One row per domain:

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

Status rules:

| Status | Meaning | Cold sends |
|---|---|---|
| warming | Inside the 21-day warmup | 0 |
| live | Passed the gate | Up to the cap |
| spare | Warmed, held in reserve | 0 |
| resting | Listed or low placement | 0 to 2 a day, follow-ups only |
| retired | Not coming back | 0; keep the registration for a year so nobody else takes the name |

## Checklist

- [ ] Names follow a brand pattern; no hyphens, digits or misspellings
- [ ] `.com` only
- [ ] 1 domain per 2 to 3 inboxes, plus 1 spare per 4 live domains
- [ ] WHOIS privacy on, auto-renew on, no add-ons
- [ ] DNS set on day 0, warmup starts day 7 or later
- [ ] Domain redirects (301) to the main site over HTTPS
- [ ] Main brand domain is not in the fleet
- [ ] Fleet sheet updated

Next: [A2. DNS authentication](a2-dns-auth.md)
