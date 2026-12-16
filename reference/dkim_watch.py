#!/usr/bin/env python3
"""Watch the DKIM record of every sending domain and alert when one goes missing, goes blank or changes.

Usage:
  dkim_watch.py [run] --domains getacme.com,tryacme.com          # dry run: print the result, store nothing
  dkim_watch.py [run] --domains-file domains.txt --apply         # store state, write the hold list, send alerts
  dkim_watch.py [run]                                            # domains from DOMAINS_FILE

For each domain and selector it looks up <selector>._domainkey.<domain> (TXT, following CNAMEs) with `dig`, then:
  OK        v=DKIM1 and a non-empty p= key; key size estimated from the key length
  WEAK      key under 2048 bits (rotate to 2048 when the provider allows)
  CHANGED   the key differs from the one stored on the last run (expected after a planned rotation only)
  EMPTY     p= is blank: the key is revoked
  MISSING   no DKIM record

With --apply:
  - state is kept in STATE_DIR/dkim_state.json (key fingerprints, never the keys themselves)
  - domains with MISSING or EMPTY are written to STATE_DIR/dkim_holds.txt. Your cap job reads that file and keeps
    those domains at 0 cold sends until DKIM passes again. A domain leaves the file on the first clean run.
  - one alert per change goes to Telegram (TELEGRAM_BOT_TOKEN + ALERT_CHAT_ID) and/or Slack (SLACK_WEBHOOK_URL)

Env:
  DOMAINS_FILE    one domain per line (# comments allowed)
  DKIM_SELECTORS  comma list, default "google" (Microsoft 365: "selector1,selector2")
  STATE_DIR       default ~/.config/outbound-playbook/state
Deps: stdlib + the `dig` command.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

DOMAIN_RE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
SELECTOR_RE = re.compile(r"^[a-z0-9-]{1,63}$")


def txt_records(name: str) -> list[str]:
    try:
        out = subprocess.run(["dig", "+short", "TXT", name], capture_output=True, text=True, timeout=20).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        raise RuntimeError(f"dig failed: {type(e).__name__}") from e
    recs = []
    for line in out.splitlines():
        parts = re.findall(r'"((?:[^"\\]|\\.)*)"', line)    # a long key arrives as several quoted strings
        if parts:
            recs.append("".join(parts))
    return recs


def inspect(domain: str, selector: str) -> dict:
    recs = [r for r in txt_records(f"{selector}._domainkey.{domain}") if "v=dkim1" in r.lower().replace(" ", "")]
    if not recs:
        return {"status": "MISSING"}
    tags = dict(kv.strip().split("=", 1) for kv in recs[0].split(";") if "=" in kv)
    key = re.sub(r"\s+", "", tags.get("p", ""))
    if not key:
        return {"status": "EMPTY"}
    try:
        der_len = len(base64.b64decode(key + "=" * (-len(key) % 4)))
    except ValueError:
        return {"status": "MISSING", "note": "p= is not valid base64"}
    bits = 2048 if der_len > 270 else 1024 if der_len > 140 else 512   # SubjectPublicKeyInfo size, rough
    fp = hashlib.sha256(key.encode()).hexdigest()[:16]
    return {"status": "OK" if bits >= 2048 else "WEAK", "bits": bits, "fp": fp}


def alert(text: str) -> None:
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("ALERT_CHAT_ID")
    hook = os.environ.get("SLACK_WEBHOOK_URL")
    try:
        if token and chat:
            data = urllib.parse.urlencode({"chat_id": chat, "text": text}).encode()
            urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=15).read()
        if hook:
            req = urllib.request.Request(hook, data=json.dumps({"text": text}).encode(),
                                         headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=15).read()
    except Exception as e:  # an alert failure must not hide the result; print the type only (URLs hold secrets)
        print(f"alert failed: {type(e).__name__}", file=sys.stderr)


def load_domains(args) -> list[str]:
    raw = []
    if args.domains:
        raw = args.domains.split(",")
    else:
        path = os.path.expanduser(args.domains_file or os.environ.get("DOMAINS_FILE", ""))
        if not path or not os.path.isfile(path):
            sys.exit("give --domains, --domains-file, or set DOMAINS_FILE")
        raw = [l.split("#")[0] for l in open(path)]
    domains = []
    for d in (x.strip().lower() for x in raw):
        if not d:
            continue
        if not DOMAIN_RE.match(d):
            sys.exit(f"invalid domain: {d}")
        domains.append(d)
    return domains


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", default="run", choices=["run"])
    ap.add_argument("--domains")
    ap.add_argument("--domains-file")
    ap.add_argument("--apply", action="store_true", help="store state, write holds, send alerts")
    args = ap.parse_args()

    selectors = [s.strip() for s in os.environ.get("DKIM_SELECTORS", "google").split(",") if s.strip()]
    if not all(SELECTOR_RE.match(s) for s in selectors):
        sys.exit("invalid DKIM_SELECTORS")
    state_dir = os.path.expanduser(os.environ.get("STATE_DIR", "~/.config/outbound-playbook/state"))
    state_path = os.path.join(state_dir, "dkim_state.json")
    state = json.load(open(state_path)) if os.path.isfile(state_path) else {}

    holds, changes, new_state, errors = [], [], {}, 0
    for d in load_domains(args):
        for s in selectors:
            k = f"{s}._domainkey.{d}"
            try:
                r = inspect(d, s)
            except RuntimeError as e:
                # Fail closed: keep the last known state, and keep the domain held if it was held.
                print(f"{k:<45} ERROR {e}")
                errors += 1
                prev = state.get(k, {})
                if prev:
                    new_state[k] = prev
                if prev.get("status") in ("MISSING", "EMPTY"):
                    holds.append(d)
                continue
            prev = state.get(k, {})
            if r["status"] in ("OK", "WEAK") and prev.get("fp") and prev["fp"] != r["fp"]:
                r["status"] = "CHANGED"
            print(f"{k:<45} {r['status']:<8} {r.get('bits', '')}")
            if r["status"] in ("MISSING", "EMPTY"):
                holds.append(d)
            if r["status"] != prev.get("status"):
                changes.append(f"{k}: {prev.get('status', 'new')} -> {r['status']}")
            new_state[k] = {"status": r["status"] if r["status"] != "CHANGED" else "OK", "fp": r.get("fp")}

    if not args.apply:
        print(f"\nDRY RUN: {len(set(holds))} domain(s) would be held; {len(changes)} change(s) would alert.")
        return

    os.makedirs(state_dir, mode=0o700, exist_ok=True)
    with open(state_path, "w") as f:
        json.dump(new_state, f, indent=1)
    with open(os.path.join(state_dir, "dkim_holds.txt"), "w") as f:
        f.write("".join(f"{d} dkim\n" for d in sorted(set(holds))))
    if errors:
        changes.append(f"{errors} lookup(s) failed; last known state kept for those keys")
    if changes:
        alert("DKIM watch\n" + "\n".join(changes[:30]))
    print(f"\nstored state; {len(set(holds))} domain(s) on hold; {len(changes)} change(s) alerted")
    sys.exit(1 if holds else 0)


if __name__ == "__main__":
    main()
