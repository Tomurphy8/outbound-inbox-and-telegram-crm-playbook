#!/usr/bin/env bash
# Set the mail DNS records for one sending domain through a DNS provider's REST API.
#
# Usage:
#   dns_records.sh <domain> [--provider google|microsoft] [--dkim '<dkim value>'] [--apply]
#
# Default is a dry run: the script prints every record and changes nothing.
# --apply sends the records to the provider API.
#
# Records:
#   MX     Google: smtp.google.com (priority 1). Microsoft: <domain-dashed>.mail.protection.outlook.com (priority 0).
#   SPF    one TXT record at the apex for the chosen provider.
#   DMARC  TXT at _dmarc, p=none first; move to p=quarantine after a clean week (edit DMARC_POLICY).
#   DKIM   Google only, when --dkim is given (TXT at google._domainkey).
#          Microsoft DKIM is two CNAMEs that the Defender portal shows; add them by hand or extend dns_add calls.
#
# Env (see .env.example):
#   DNS_API_BASE   base URL of the provider API, for example https://api.your-dns-provider.example/v1
#   DNS_API_TOKEN  API token with DNS edit rights on the sending domains only
#   DMARC_RUA      mailbox for DMARC aggregate reports (default dmarc@<domain>)
#   DMARC_POLICY   none | quarantine | reject (default none)
#
# Provider API shape: this script assumes a common pattern,
#   POST $DNS_API_BASE/zones/<domain>/records  {"type","name","content","ttl","priority"}
# with a Bearer token. Edit dns_add() to match your provider's documented API.

set -euo pipefail

usage() { sed -n '2,10p' "$0"; exit 2; }

domain="${1:-}"; [ -n "$domain" ] || usage
case "$domain" in -*) usage ;; esac
shift
provider="google"; dkim=""; apply=0
while [ $# -gt 0 ]; do
  case "$1" in
    --provider) provider="${2:?}"; shift 2 ;;
    --dkim) dkim="${2:?}"; shift 2 ;;
    --apply) apply=1; shift ;;
    --dry-run) apply=0; shift ;;
    *) usage ;;
  esac
done

if ! printf '%s' "$domain" | grep -Eq '^[a-z0-9-]+(\.[a-z0-9-]+)+$'; then
  echo "invalid domain: $domain" >&2; exit 2
fi

rua="${DMARC_RUA:-dmarc@$domain}"
policy="${DMARC_POLICY:-none}"
ttl=3600

json_escape() { python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$1"; }

dns_add() {   # type name content [priority]
  local type="$1" name="$2" content="$3" prio="${4:-}"
  local shown="$name"; [ "$name" = "@" ] && shown="$domain" || shown="$name.$domain"
  printf '%-6s %-32s %s %s\n' "$type" "$shown" "${prio:+prio=$prio }" "$content"
  [ "$apply" -eq 1 ] || return 0
  : "${DNS_API_BASE:?set DNS_API_BASE}" "${DNS_API_TOKEN:?set DNS_API_TOKEN}"
  local body
  body=$(printf '{"type":"%s","name":"%s","content":%s,"ttl":%s%s}' \
    "$type" "$name" "$(json_escape "$content")" "$ttl" "${prio:+,\"priority\":$prio}")
  # The token goes in a header, never in the URL, so it stays out of proxy and server logs.
  curl -sS --fail-with-body --max-time 30 -X POST \
    -H "Authorization: Bearer ${DNS_API_TOKEN}" -H "Content-Type: application/json" \
    --data "$body" "${DNS_API_BASE}/zones/${domain}/records" >/dev/null
  echo "       written"
}

[ "$apply" -eq 1 ] && echo "== APPLY: writing records for $domain" || echo "== DRY RUN for $domain (add --apply to write)"

case "$provider" in
  google)
    dns_add MX "@" "smtp.google.com" 1
    dns_add TXT "@" "v=spf1 include:_spf.google.com ~all"
    ;;
  microsoft)
    dashed="${domain//./-}"
    dns_add MX "@" "${dashed}.mail.protection.outlook.com" 0
    dns_add TXT "@" "v=spf1 include:spf.protection.outlook.com ~all"
    ;;
  *) echo "unknown provider: $provider" >&2; exit 2 ;;
esac

dns_add TXT "_dmarc" "v=DMARC1; p=${policy}; rua=mailto:${rua}; adkim=s; aspf=s; pct=100"

if [ -n "$dkim" ]; then
  if [ "$provider" != "google" ]; then
    echo "--dkim is for Google. Microsoft DKIM uses two CNAMEs from the Defender portal." >&2; exit 2
  fi
  case "$dkim" in v=DKIM1*) ;; *) echo "DKIM value must start with v=DKIM1" >&2; exit 2 ;; esac
  dns_add TXT "google._domainkey" "$dkim"
else
  echo "NOTE: DKIM not set. Generate it in the mail admin console, then re-run with --dkim '<value>'."
fi

echo "== Check after propagation: ./health_check.sh $domain"
