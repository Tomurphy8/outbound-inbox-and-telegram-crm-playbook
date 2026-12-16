#!/usr/bin/env python3
"""Connect mailboxes to Smartlead and control warmup and daily caps through its API.

Usage:
  connect_smartlead.py list
  connect_smartlead.py add --email jordan@getacme.com --name "Jordan Lee" [--max-per-day 0] [--provider google|microsoft] [--apply]
  connect_smartlead.py warmup --email jordan@getacme.com --per-day 30 --rampup 2 --reply-rate 35 [--off] [--apply]
  connect_smartlead.py cap --email jordan@getacme.com --max-per-day 0 [--apply]

Every write is a dry run unless --apply is given. `list` only reads.

`add` connects a mailbox over SMTP/IMAP with an app password. It asks for the password at a hidden prompt (or reads
it from the SMARTLEAD_MAILBOX_PASSWORD env var), so the password never lands in shell history or in `ps` output.
Use the mailbox's APP password (2-step verification must be on), never the login password. Where you can, connect
mailboxes with the OAuth button in the Smartlead app instead; then you need no password at all.

Env: SMARTLEAD_API_KEY.
Smartlead sends the API key as a query parameter, so this script never prints or logs a full URL.
Endpoints used (Smartlead API v1): GET /email-accounts/, POST /email-accounts/save,
POST /email-accounts/{id}/warmup, POST /email-accounts/{id} (cap). Check the vendor's API reference before you change a body.
Deps: stdlib only.
"""
import argparse
import getpass
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://server.smartlead.ai/api/v1"
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")
HOSTS = {
    "google": {"smtp_host": "smtp.gmail.com", "smtp_port": 465, "imap_host": "imap.gmail.com", "imap_port": 993},
    "microsoft": {"smtp_host": "smtp.office365.com", "smtp_port": 587, "imap_host": "outlook.office365.com",
                  "imap_port": 993},
}


def api_key() -> str:
    key = os.environ.get("SMARTLEAD_API_KEY", "").strip()
    if not key:
        sys.exit("Set SMARTLEAD_API_KEY (see .env.example)")
    return key


def call(method: str, path: str, body: dict | None = None, **params):
    query = urllib.parse.urlencode({"api_key": api_key(), **params})
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"{BASE}{path}?{query}", data=data, method=method,
                                 headers={"Content-Type": "application/json", "User-Agent": "outbound-playbook/1.0"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(int(e.headers.get("Retry-After") or 10 * 2 ** attempt))
                continue
            # Print the path and status only: the URL holds the API key.
            sys.exit(f"Smartlead {method} {path} failed: HTTP {e.code} {e.read()[:300]!r}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 3:
                sys.exit(f"Smartlead {method} {path} failed: {type(e).__name__}")
            time.sleep(5 * 2 ** attempt)   # backoff that doubles


def all_accounts() -> list[dict]:
    out, offset = [], 0
    while True:
        page = call("GET", "/email-accounts/", offset=offset, limit=100)
        rows = page if isinstance(page, list) else page.get("data", [])
        out += rows
        if len(rows) < 100:
            return out
        offset += 100


def find_account(email: str) -> dict:
    for a in all_accounts():
        if (a.get("from_email") or "").lower() == email.lower():
            return a
    sys.exit(f"mailbox not found in Smartlead: {email}")


def check_email(email: str) -> str:
    if not EMAIL_RE.match(email):
        sys.exit(f"invalid email: {email}")
    return email


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")

    add = sub.add_parser("add")
    add.add_argument("--email", required=True)
    add.add_argument("--name", required=True, help="the real name of the person who owns the mailbox")
    add.add_argument("--max-per-day", type=int, default=0, help="cold sends a day; keep 0 during warmup")
    add.add_argument("--provider", choices=sorted(HOSTS), default="google")
    add.add_argument("--apply", action="store_true")

    wu = sub.add_parser("warmup")
    wu.add_argument("--email", required=True)
    wu.add_argument("--per-day", type=int, default=30)
    wu.add_argument("--rampup", type=int, default=2)
    wu.add_argument("--reply-rate", type=int, default=35)
    wu.add_argument("--off", action="store_true")
    wu.add_argument("--apply", action="store_true")

    cap = sub.add_parser("cap")
    cap.add_argument("--email", required=True)
    cap.add_argument("--max-per-day", type=int, required=True)
    cap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    if args.cmd == "list":
        for a in all_accounts():
            warm = (a.get("warmup_details") or {}).get("status", "off")
            print(f'{a.get("id")!s:>9}  {a.get("from_email", ""):<40} cap={a.get("message_per_day")}  warmup={warm}')
        return

    email = check_email(args.email)

    if args.cmd == "add":
        if not 0 <= args.max_per_day <= 25:
            sys.exit("--max-per-day must be 0 to 25 (this playbook caps cold sends at 20 to 25 a day)")
        body = {"id": None, "from_name": args.name, "from_email": email, "user_name": email,
                "max_email_per_day": args.max_per_day, "type": "SMTP", **HOSTS[args.provider]}
        if not args.apply:
            print("[dry-run] would POST /email-accounts/save with:")
            print(json.dumps({**body, "password": "<hidden>"}, indent=2))
            return
        pw = os.environ.get("SMARTLEAD_MAILBOX_PASSWORD") or getpass.getpass(f"App password for {email}: ")
        if not pw.strip():
            sys.exit("no password given")
        res = call("POST", "/email-accounts/save", {**body, "password": pw})
        del pw
        safe = {k: v for k, v in (res or {}).items() if k in ("ok", "id", "email_account_id", "message", "status")} if isinstance(res, dict) else {}
        print(json.dumps(safe or {"result": "saved; response hidden"}, indent=2))

    elif args.cmd == "warmup":
        if not args.off and not (5 <= args.per_day <= 40 and 1 <= args.rampup <= 5 and 20 <= args.reply_rate <= 50):
            sys.exit("out of range: --per-day 5 to 40, --rampup 1 to 5, --reply-rate 20 to 50")
        body = {"warmup_enabled": not args.off, "total_warmup_per_day": args.per_day,
                "daily_rampup": args.rampup, "reply_rate_percentage": args.reply_rate}
        if not args.apply:
            print(f"[dry-run] would set warmup on {email}: {json.dumps(body)}")
            return
        acct = find_account(email)
        print(json.dumps(call("POST", f'/email-accounts/{acct["id"]}/warmup', body), indent=2)[:1000])

    elif args.cmd == "cap":
        if not 0 <= args.max_per_day <= 25:
            sys.exit("--max-per-day must be 0 to 25")
        if not args.apply:
            print(f"[dry-run] would set the daily cap on {email} to {args.max_per_day}")
            return
        acct = find_account(email)
        body = {"max_email_per_day": args.max_per_day}
        print(json.dumps(call("POST", f'/email-accounts/{acct["id"]}', body), indent=2)[:1000])


if __name__ == "__main__":
    main()
