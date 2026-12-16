# A2. DNS authentication: MX, SPF, DKIM, DMARC

Gmail, Outlook and Yahoo accept your cold email, because each sending domain proves that the mail is really from you.

Publish 4 records (MX, SPF, DKIM, DMARC) on each sending domain, check them with `dig`, then read the header of a test message.

In this doc:

- [What each record does](#what-each-record-does)
- [Google Workspace records](#google-workspace-records)
- [Microsoft 365 records](#microsoft-365-records)
- [DMARC: start with monitoring, then enforce](#dmarc-start-with-monitoring-then-enforce)
- [Verify with dig](#verify-with-dig)
- [Common errors](#common-errors)

## What each record does

Publish all four records before the first email. Since February 2024, Gmail and Yahoo reject or junk mail that fails authentication. Microsoft followed in 2025 for high-volume senders. Replace the example domain `getacme.com` with yours.

| Record | Question it answers | Where it lives |
|---|---|---|
| MX | Which servers receive mail for this domain? | `getacme.com` |
| SPF | Which servers may send mail for this domain? | TXT on `getacme.com` |
| DKIM | Did the domain owner sign this message, unchanged? | TXT (Google) or CNAME (Microsoft) on `<selector>._domainkey.getacme.com` |
| DMARC | What does a receiver do on failure, and where do reports go? | TXT on `_dmarc.getacme.com` |

DMARC passes when SPF or DKIM passes on the `From` domain ("alignment"). The setups below align both.

## Google Workspace records

| Type | Host / name | Value | TTL | Priority |
|---|---|---|---|---|
| MX | `@` | `smtp.google.com` | 3600 | 1 |
| TXT (SPF) | `@` | `v=spf1 include:_spf.google.com ~all` | 3600 | |
| TXT (DKIM) | `google._domainkey` | `v=DKIM1; k=rsa; p=<public key from Google Admin>` | 3600 | |
| TXT (DMARC) | `_dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc-reports@acme.com; adkim=s; aspf=s` | 3600 | |
| TXT (verification) | `@` | `google-site-verification=<value Google shows>` | 3600 | |

Notes:

- Use the single MX `smtp.google.com` (priority 1) or the five older `aspmx` records. Never mix the two styles.
- Generate DKIM in Google Admin: Apps > Google Workspace > Gmail > Authenticate email > select the domain > Generate new record. Choose 2048-bit. This step has no API and takes a person about 2 minutes per domain. When the TXT record is live, click "Start authentication".
- Keep the verification TXT. Google checks it again later.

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

- Copy the MX value from Microsoft 365 admin center > Settings > Domains. Newer tenants can get a suffix other than `.mail.protection.outlook.com`.
- DKIM: Microsoft Defender portal > Email & collaboration > Policies & rules > Threat policies > Email authentication settings > DKIM. Copy the two CNAME values for the domain, because they differ per tenant. Publish them, then switch "Sign messages for this domain with DKIM signatures" on.

## Zone file form

The Google records as a BIND zone file, which many DNS hosts import:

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
2. Merge all senders into one record: `v=spf1 include:_spf.google.com include:servers.mcsv.net ~all`.
3. Stay under 10 DNS lookups. Each `include`, `a`, `mx` and `redirect` counts, nested includes too. Add no extra tools to a sending domain's SPF.
4. Use `~all` (soft fail). Use `-all` (hard fail) only when nothing else sends for the domain.
5. Add no SPF include for the sequencer (Smartlead, Instantly). It sends through your Google or Microsoft inbox.

## DKIM rules

1. Use 2048-bit keys. Some receivers rate 1024-bit keys lower.
2. A TXT string holds 255 characters, and a 2048-bit key is about 400 characters. If your DNS host does not split the key, split it into quoted strings of 255 characters or less, as in the zone file.
3. Paste the key with no line breaks or extra spaces inside the `p=` value.
4. When the record is live, turn signing on in the admin console. The record alone signs nothing.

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
| `rua` | Where receivers send daily aggregate reports | an address you read, or a DMARC report service |
| `adkim` | DKIM alignment: `s` strict (exact domain), `r` relaxed (subdomains allowed) | `s` |
| `aspf` | SPF alignment | `s` |
| `pct` | Share of failing mail the policy covers | omit (defaults to 100) |

In week 1, expect one source (Google or Microsoft) with SPF and DKIM passing in the reports. Look for any other service that sends as your domain. Then move to `p=quarantine`. Gmail and Yahoo bulk sender rules require DMARC. `p=none` meets the minimum, and `quarantine` also stops spoofing.

### Sending reports to another domain

When `rua` points to another domain (`dmarc-reports@acme.com` for `getacme.com`), add this record on the report domain:

| Type | Host | Value |
|---|---|---|
| TXT | `getacme.com._report._dmarc.acme.com` | `v=DMARC1` |

Without it, many receivers send no reports. A wildcard (`*._report._dmarc.acme.com`) covers every sending domain.

## Custom tracking domain (only if tracking is on)

This playbook keeps open and click tracking off (see [A5](a5-sequencer.md)). If you turn tracking on, use a subdomain of the sending domain. Never use the sequencer's shared tracking domain, because many senders share its reputation.

| Type | Host | Value |
|---|---|---|
| CNAME | `track` (so `track.getacme.com`) | the target your sequencer shows in its custom tracking settings |

Copy the target from the sequencer's settings page, because vendors change it.

## BIMI (optional)

Skip BIMI on sending domains; the cost is rarely worth it. BIMI shows your logo next to brand mail in supported email apps. It needs:

1. DMARC at `p=quarantine` or `p=reject`, with `pct=100`.
2. The logo as an SVG Tiny Portable/Secure (SVG Tiny PS) file on HTTPS.
3. For Gmail, a Verified Mark Certificate (needs a registered trademark) or a Common Mark Certificate. Both have a yearly fee.


| Type | Host | Value |
|---|---|---|
| TXT | `default._bimi` | `v=BIMI1; l=https://acme.com/bimi/logo.svg; a=https://acme.com/bimi/vmc.pem` |

## Set the records with the reference script

`reference/dns_records.sh` writes these records for one domain through a DNS provider API. Without `--apply` it only prints them.

```bash
# Print the Google records for getacme.com (no changes)
./reference/dns_records.sh getacme.com --provider google

# Write MX, SPF and DMARC
./reference/dns_records.sh getacme.com --provider google --apply

# Later, after you generate DKIM in Google Admin, add it
./reference/dns_records.sh getacme.com --provider google \
  --dkim 'v=DKIM1; k=rsa; p=MIIBIjANBgkqh...' --apply
```

Set `DNS_API_BASE` and `DNS_API_TOKEN` in your `.env` (see `reference/.env.example`). Change the one API function in the script to fit your DNS host.

## Verify with dig

Run these checks after every change. With a TTL of 3600, caches can keep the old answer for up to an hour.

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

Then run the health check on all four records and two blocklists:

```bash
./reference/health_check.sh getacme.com tryacme.com acmehq.com
```

It exits 0 when every check passes, so cron can alert on any other exit code.

## Read a message header

A `dig` check proves that a record exists. A test header proves that real mail passes.

1. Send one normal email from the new inbox to a personal Gmail or Outlook address.
2. In Gmail, open the message > three-dot menu > Show original. In Outlook, open File > Properties (desktop) or View > View message details (web).
3. Find the `Authentication-Results` line. A good result:

```text
Authentication-Results: mx.google.com;
       dkim=pass header.i=@getacme.com header.s=google header.b=AbCdEf12;
       spf=pass (google.com: domain of jordan@getacme.com designates 192.0.2.41 as permitted sender) smtp.mailfrom=jordan@getacme.com;
       dmarc=pass (p=QUARANTINE sp=QUARANTINE dis=NONE) header.from=getacme.com
```

| Field | Must show | If not |
|---|---|---|
| `dkim=pass` with `header.i=@getacme.com` | Your sending domain signs | DKIM not published, not started, or key pasted wrong |
| `spf=pass` with `smtp.mailfrom=...@getacme.com` | Your domain is the envelope sender | SPF missing, duplicated, or over 10 lookups |
| `dmarc=pass` with `header.from=getacme.com` | Alignment works | Fix DKIM first; DMARC follows |

Gmail's "Show original" view also lists PASS or FAIL for each at the top.

## Common errors

| Symptom | Cause | Fix |
|---|---|---|
| `spf=permerror` | Two SPF records, or more than 10 lookups | Merge into one record; remove unused includes |
| `dkim=neutral (no key)` | Selector record missing or not yet visible | Check `dig TXT google._domainkey.<domain>`; wait for TTL |
| `dkim=fail (bad signature)` | Key has spaces or line breaks, or a bad split | Re-paste as one string |
| `dmarc=fail` with SPF and DKIM pass | Passing domain differs from the `From` domain | Send from an inbox on that domain; check `adkim`/`aspf` |
| Google Admin shows "DKIM not authenticating" | "Start authentication" not clicked | Click it after the record resolves |
| MX lookup returns the registrar's parking server | Old default records | Delete the registrar's default MX and A records |

## Checklist

- [ ] One MX set, one SPF record with the provider include only
- [ ] DKIM 2048-bit published and signing on
- [ ] DMARC `p=none` with `rua` in week 1, `p=quarantine` from week 2
- [ ] `rua` authorization record, if reports go to another domain
- [ ] No tracking domain unless tracking is on
- [ ] `health_check.sh` exits 0
- [ ] Test header shows `spf=pass`, `dkim=pass`, `dmarc=pass`

Next: [A3. Inboxes](a3-inboxes.md)
