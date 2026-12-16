#!/usr/bin/env bash
# Sending-domain health check: auth records present, plus Spamhaus DBL and SURBL listings.
# Read only. Safe to run from cron.
#
# Usage:
#   health_check.sh [--blocklists-only] <domain> [domain ...]
#
# Exit code: 0 all clean, 1 a check failed or a domain is listed, 3 only "unknown" results (lookup refused).
#
# Env (optional):
#   DKIM_SELECTORS      comma list, default "google" (Microsoft 365: "selector1,selector2")
#   BLOCKLIST_RESOLVER  IP of your own recursive resolver; public resolvers are refused by Spamhaus and SURBL
#   SPAMHAUS_DQS_KEY    free Spamhaus Data Query Service key; lets lookups work through any resolver
#
# Return codes the blocklists use:
#   Spamhaus DBL  127.0.1.x = listed. 127.255.255.x = query refused (public or unregistered resolver).
#   SURBL         127.0.0.x with x > 1 = listed. 127.0.0.1 = query refused.

set -uo pipefail

only_bl=0
if [ "${1:-}" = "--blocklists-only" ]; then only_bl=1; shift; fi
[ $# -gt 0 ] || { sed -n '5,6p' "$0"; exit 2; }

resolver=()
[ -n "${BLOCKLIST_RESOLVER:-}" ] && resolver=("@${BLOCKLIST_RESOLVER}")
fail=0; unknown=0

check_dbl() {
  local d="$1" ans zone="dbl.spamhaus.org"
  [ -n "${SPAMHAUS_DQS_KEY:-}" ] && zone="${SPAMHAUS_DQS_KEY}.dbl.dq.spamhaus.net"
  ans=$(dig +short ${resolver[@]+"${resolver[@]}"} "$d.$zone" A | grep -E '^127\.' | head -1)
  case "$ans" in
    "") echo "DBL    clean" ;;
    127.255.255.*) echo "DBL    UNKNOWN (query refused: $ans; use BLOCKLIST_RESOLVER or SPAMHAUS_DQS_KEY)"; unknown=1 ;;
    127.0.1.*) echo "DBL    LISTED ($ans)  <- stop sending from this domain today"; fail=1 ;;
    *) echo "DBL    UNEXPECTED ($ans)"; unknown=1 ;;
  esac
}

check_surbl() {
  local d="$1" ans
  ans=$(dig +short ${resolver[@]+"${resolver[@]}"} "$d.multi.surbl.org" A | grep -E '^127\.' | head -1)
  case "$ans" in
    "") echo "SURBL  clean" ;;
    127.0.0.1) echo "SURBL  UNKNOWN (query refused; use BLOCKLIST_RESOLVER)"; unknown=1 ;;
    127.0.0.*) echo "SURBL  LISTED ($ans)  <- rest the domain: follow-ups only, 2 a day, request removal"; fail=1 ;;
    *) echo "SURBL  UNEXPECTED ($ans)"; unknown=1 ;;
  esac
}

for d in "$@"; do
  if ! printf '%s' "$d" | grep -Eq '^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$'; then
    echo "skip invalid domain: $d"; fail=1; continue
  fi
  echo "=== $d ==="
  if [ "$only_bl" -eq 0 ]; then
    mx=$(dig +short MX "$d" | head -1)
    if [ "$mx" = "0 ." ]; then echo "MX     NULL MX (domain accepts no mail)"; fail=1
    elif [ -n "$mx" ]; then echo "MX     ok: $mx"; else echo "MX     MISSING"; fail=1; fi

    spf=$(dig +short TXT "$d" | tr -d '"' | grep -i '^v=spf1' || true)
    spf_count=$(printf '%s\n' "$spf" | grep -ci '^v=spf1' || true)
    if [ "$spf_count" = "1" ]; then echo "SPF    ok: $spf"
    elif [ "$spf_count" = "0" ]; then echo "SPF    MISSING"; fail=1
    else echo "SPF    TWO OR MORE RECORDS (merge into one)"; fail=1; fi

    dmarc=$(dig +short TXT "_dmarc.$d" | tr -d '"' | grep -i '^v=DMARC1' || true)
    if [ -n "$dmarc" ]; then echo "DMARC  ok: $dmarc"; else echo "DMARC  MISSING"; fail=1; fi

    IFS=',' read -r -a selectors <<< "${DKIM_SELECTORS:-google}"
    for s in "${selectors[@]}"; do
      dk=$(dig +short TXT "$s._domainkey.$d" | tr -d '" ' | grep -i 'v=DKIM1' || true)
      if [ -z "$dk" ]; then echo "DKIM   MISSING ($s)"; fail=1
      elif printf '%s' "$dk" | grep -Eq 'p=[A-Za-z0-9+/]'; then echo "DKIM   ok ($s)"
      else echo "DKIM   EMPTY KEY ($s: p= is blank, the key is revoked)"; fail=1; fi
    done
  fi
  check_dbl "$d"
  check_surbl "$d"
  echo
done

if [ "$fail" -ne 0 ]; then exit 1; fi
if [ "$unknown" -ne 0 ]; then exit 3; fi
exit 0
