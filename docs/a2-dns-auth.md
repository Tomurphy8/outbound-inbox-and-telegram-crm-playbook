# A2. DNS authentication: MX, SPF, DKIM, DMARC

Every sending domain needs four records before any inbox sends a single email: MX, SPF, DKIM and DMARC. Since February 2024, Gmail and Yahoo reject or junk mail that fails authentication, and Microsoft followed in 2025 for high-volume senders. This doc gives the exact records for the example domain `getacme.com`, the commands to check them, and how to read a message header.

Replace `getacme.com` with your domain everywhere.

## What each record does

| Record | Question it answers | Where it lives |
|---|---|---|
| MX | Which servers receive mail for this domain? | `getacme.com` |
| SPF | Which servers may send mail for this domain? | TXT on `getacme.com` |
| DKIM | Was this message signed by the domain owner, and was it changed in transit? | TXT (Google) or CNAME (Microsoft) on `<selector>._domainkey.getacme.com` |
| DMARC | What should a receiver do when SPF and DKIM fail, and where should it send reports? | TXT on `_dmarc.getacme.com` |

DMARC passes when SPF or DKIM passes and the passing domain aligns with the `From` domain. With a Google Workspace or Microsoft 365 mailbox on `getacme.com`, both align when set up as below.

## Google Workspace records

| Type | Host / name | Value | TTL | Priority |
|---|---|---|---|---|
| MX | `@` | `smtp.google.com` | 3600 | 1 |
| TXT (SPF) | `@` | `v=spf1 include:_spf.google.com ~all` | 3600 | |
| TXT (DKIM) | `google._domainkey` | `v=DKIM1; k=rsa; p=<public key from Google Admin>` | 3600 | |
| TXT (DMARC) | `_dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.com; adkim=s; aspf=s` | 3600 | |
| TXT (verification) | `@` | `google-site-verification=<value Google shows>` | 3600 | |

Notes:

- Google moved new setups to the single MX `smtp.google.com` with priority 1. Older guides list five `aspmx` records. Either works; use one style, not both.
- Generate DKIM in Google Admin: Apps > Google Workspace > Gmail > Authenticate email > select the domain > Generate new record. Choose 2048-bit. Google has no API for this step, so it takes a person about 2 minutes per domain. After the TXT record is live, click "Start authentication" in the same screen.
- The verification TXT appears when you add the domain to the Workspace org. Keep it; Google checks it again later.

## Microsoft 365 records

| Type | Host / name | Value | TTL | Priority |
|---|---|---|---|---|
| MX | `@` | `getacme-com.mail.protection.outlook.com` | 3600 | 0 |
| TXT (SPF) | `@` | `v=spf1 include:spf.protection.outlook.com ~all` | 3600 | |
| CNAME (DKIM 1) | `selector1._domainkey` | value copied from the Defender portal | 3600 | |
| CNAME (DKIM 2) | `selector2._domainkey` | value copied from the Defender portal | 3600 | |
| TXT (DMARC) | `_dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.com; adkim=s; aspf=s` | 3600 | |
| TXT (verification) | `@` | `MS=ms<digits>` (value the admin center shows) | 3600 | |
| CNAME | `autodiscover` | `autodiscover.outlook.com` | 3600 | |

Notes:

- The MX host is your domain with dots replaced by dashes, then `.mail.protection.outlook.com`. Copy the exact value from Microsoft 365 admin center > Settings > Domains, because newer tenants can get a different suffix.
- DKIM for Microsoft: Microsoft Defender portal > Email & collaboration > Policies & rules > Threat policies > Email authentication settings > DKIM. Select the domain, copy the two CNAME values, publish them, then switch "Sign messages for this domain with DKIM signatures" on. The CNAME targets differ per tenant, so always copy them.

## Zone file form

The same Google records as a BIND zone snippet. Many DNS hosts accept this as an import.

```zone
$ORIGIN getacme.com.
@                   3600 IN MX    1 smtp.google.com.
@                   3600 IN TXT   "v=spf1 include:_spf.google.com ~all"
@                   3600 IN TXT   "google-site-verification=REPLACE_WITH_VALUE"
_dmarc              3600 IN TXT   "v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.com; adkim=s; aspf=s"
google._domainkey   3600 IN TXT   ( "v=DKIM1; k=rsa; p=MIIBIjANBgkqh...first-255-characters..."
                                    "...rest-of-the-key..." )
```

## SPF rules

1. Publish one SPF record per domain. Two `v=spf1` records make SPF fail with a "permerror".
2. If a domain sends through more than one service, merge them into one record: `v=spf1 include:_spf.google.com include:servers.mcsv.net ~all`.
3. SPF allows at most 10 DNS lookups. Each `include`, `a`, `mx` and `redirect` counts, and nested includes count too. Cold sending domains send through one mailbox provider only, so they stay far below the limit. Do not add tools to a sending domain's SPF "just in case".
4. Use `~all` (soft fail). `-all` (hard fail) is fine once you are sure nothing else sends for the domain.
5. Your sequencer (Smartlead, Instantly) sends through your Google or Microsoft mailbox over SMTP or OAuth. It does not need its own SPF include.

## DKIM rules

1. Use 2048-bit keys. 1024-bit keys still pass but some receivers rate them lower.
2. A TXT string can hold 255 characters. A 2048-bit key is about 400 characters. Most DNS hosts split it for you. If yours does not, split the value into quoted strings of 255 characters or less, as in the zone file above. Receivers join them back together.
3. Paste the key with no line breaks and no extra spaces inside the `p=` value.
4. After the record is live, turn signing on in the admin console. Publishing the record alone does not sign mail.

## DMARC: start with monitoring, then enforce

| Week | Policy | Record |
|---|---|---|
| Week 1 | Monitor | `v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.com; adkim=s; aspf=s` |
| Week 2 onward | Quarantine | `v=DMARC1; p=quarantine; rua=mailto:dmarc-reports@acme.com; adkim=s; aspf=s` |
| Optional later | Reject | `v=DMARC1; p=reject; rua=mailto:dmarc-reports@acme.com; adkim=s; aspf=s` |

Tags:

| Tag | Meaning | Value here |
|---|---|---|
| `p` | Policy for mail that fails DMARC | `none`, then `quarantine` |
| `rua` | Where receivers send daily aggregate reports | a mailbox you read, or a DMARC report service |
| `adkim` | DKIM alignment: `s` strict (exact domain), `r` relaxed (subdomains allowed) | `s` |
| `aspf` | SPF alignment | `s` |
| `pct` | Share of failing mail the policy applies to | omit (defaults to 100) |

Read the reports in week 1. You should see one source (Google or Microsoft) with SPF and DKIM passing. Anything else sending as your domain shows up here. Then move to `p=quarantine`. Gmail and Yahoo bulk sender rules require a DMARC record; `p=none` meets the minimum, but `quarantine` protects the domain from spoofing.

### Sending reports to another domain

If `rua` points to a different domain (for example `dmarc-reports@acme.com` for the sending domain `getacme.com`), the receiving domain must allow it. Add this TXT record on the report domain:

| Type | Host | Value |
|---|---|---|
| TXT | `getacme.com._report._dmarc.acme.com` | `v=DMARC1` |

Without it, many receivers skip the reports. A wildcard (`*._report._dmarc.acme.com`) covers every sending domain at once.

## Custom tracking domain (only if tracking is on)

This playbook keeps open and click tracking off (see [A5](a5-sequencer.md)). If you turn tracking on, never use the sequencer's shared tracking domain, because many senders share it and its reputation is not yours. Set a custom tracking domain on a subdomain of the sending domain:

| Type | Host | Value |
|---|---|---|
| CNAME | `track` (so `track.getacme.com`) | the target your sequencer shows in its custom tracking settings |

Copy the target from the sequencer's settings page. Do not copy it from a blog post; vendors change it.

## BIMI (optional)

BIMI shows your logo next to the message in supported inboxes. It adds trust for brand mail. For cold sending domains it is rarely worth the cost.

Prerequisites:

1. DMARC at `p=quarantine` or `p=reject`, with `pct=100`.
2. The logo as an SVG Tiny Portable/Secure (SVG Tiny PS) file on HTTPS.
3. For Gmail: a Verified Mark Certificate (needs a registered trademark) or a Common Mark Certificate. Both cost money every year.

Record:

| Type | Host | Value |
|---|---|---|
| TXT | `default._bimi` | `v=BIMI1; l=https://acme.com/bimi/logo.svg; a=https://acme.com/bimi/vmc.pem` |

## Set the records with the reference script

`reference/dns_records.sh` builds the records above for one domain and pushes them through a DNS provider API. It defaults to a dry run that prints what it would write.

```bash
# Print the Google records for getacme.com (no changes)
./reference/dns_records.sh getacme.com --provider google

# Write MX, SPF and DMARC
./reference/dns_records.sh getacme.com --provider google --apply

# Later, after you generate DKIM in Google Admin, add it
./reference/dns_records.sh getacme.com --provider google \
  --dkim 'v=DKIM1; k=rsa; p=MIIBIjANBgkqh...' --apply
```

Set `DNS_API_BASE` and `DNS_API_TOKEN` in your `.env` first (see `reference/.env.example`). Adapt the one API function in the script to your DNS host.

## Verify with dig

Run these after every change. DNS can take minutes to hours to update; a TTL of 3600 means caches can hold the old answer for up to an hour.

```bash
D=getacme.com

# MX
dig +short MX $D
# expect: 1 smtp.google.com.

# SPF (exactly one line starting with v=spf1)
dig +short TXT $D | grep -i 'v=spf1'
# expect: "v=spf1 include:_spf.google.com ~all"

# DKIM, Google
dig +short TXT google._domainkey.$D
# expect: "v=DKIM1; k=rsa; p=MIIB..."

# DKIM, Microsoft
dig +short CNAME selector1._domainkey.$D
dig +short CNAME selector2._domainkey.$D

# DMARC
dig +short TXT _dmarc.$D
# expect: "v=DMARC1; p=quarantine; rua=mailto:..."

# Ask an outside resolver to rule out a local cache
dig +short TXT _dmarc.$D @1.1.1.1

# Tracking domain, if used
dig +short CNAME track.$D
```

Then run the health check, which tests all four records and two blocklists for any number of domains:

```bash
./reference/health_check.sh getacme.com tryacme.com acmehq.com
```

It exits 0 when every check passes, so cron can alert on a non-zero exit.

## Read a message header

DNS checks prove the records exist. A header proves they work on real mail.

1. Send one normal email from the new inbox to a personal Gmail or Outlook address you control.
2. In Gmail, open the message > three-dot menu > Show original. In Outlook, open the message > File > Properties (desktop) or View > View message details (web).
3. Find the `Authentication-Results` line written by the receiver.

A good result looks like this:

```text
Authentication-Results: mx.google.com;
       dkim=pass header.i=@getacme.com header.s=google header.b=AbCdEf12;
       spf=pass (google.com: domain of jordan@getacme.com designates 192.0.2.41 as permitted sender) smtp.mailfrom=jordan@getacme.com;
       dmarc=pass (p=QUARANTINE sp=QUARANTINE dis=NONE) header.from=getacme.com
```

Check three things:

| Field | Must show | If not |
|---|---|---|
| `dkim=pass` with `header.i=@getacme.com` | The signing domain is your sending domain | DKIM not published, signing not started, or key pasted wrong |
| `spf=pass` with `smtp.mailfrom=...@getacme.com` | The envelope sender is your domain | SPF record missing, duplicated, or over 10 lookups |
| `dmarc=pass` with `header.from=getacme.com` | Alignment works | Fix DKIM first; DMARC follows |

Gmail's "Show original" view also prints a summary box with SPF, DKIM and DMARC as PASS or FAIL at the top.

## Common errors

| Symptom | Cause | Fix |
|---|---|---|
| `spf=permerror` | Two SPF records, or more than 10 lookups | Merge into one record; remove unused includes |
| `dkim=neutral (no key)` | Selector record missing or not yet visible | Check `dig TXT google._domainkey.<domain>`; wait for TTL |
| `dkim=fail (bad signature)` | Key pasted with spaces or line breaks, or split wrong | Re-paste as one string; let the DNS host split it |
| `dmarc=fail` with SPF and DKIM pass | Alignment: the passing domain differs from the `From` domain | Send from a mailbox on the same domain; check `adkim`/`aspf` |
| Google Admin shows "DKIM not authenticating" | Record live but "Start authentication" not clicked | Click it after the record resolves |
| MX lookup returns the registrar's parking server | Old default records left in place | Delete the registrar's default MX and A records for email |

## Checklist

- [ ] One MX set for the mailbox provider
- [ ] One SPF record, provider include only
- [ ] DKIM 2048-bit published and signing turned on
- [ ] DMARC `p=none` with `rua` in week 1, `p=quarantine` from week 2
- [ ] External `rua` authorization record, if reports go to another domain
- [ ] No tracking domain unless tracking is on
- [ ] `health_check.sh` exits 0
- [ ] A test message header shows `spf=pass`, `dkim=pass`, `dmarc=pass`

Next: [A3. Inboxes](a3-inboxes.md)
