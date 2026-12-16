#!/usr/bin/env python3
"""Small ChainBD API client (stdlib only). Reads are live; every write is a dry run until you add a flag.

Commands:
  whoami                                   scopes, plan and limits of the key
  settings                                 settings and today's Telegram send budget
  dialogs [--limit N]                      recent chats
  folders                                  Telegram folders
  contacts [--search S] [--all] [--limit N]
  add-contact --name N [--email E] [--title T] [--website W] [--notes X] [--telegram-id ID] [--apply]
  tag --telegram-id ID --tag-id TAG [--apply]               adds one tag and keeps the existing ones
  campaigns                                campaigns with reply and progress stats
  create-campaign --name N --step "text" [--step "text" ...] [--delay-days D] [--apply]   creates a draft
  queue --recipient R --body B [--channel telegram|email] [--subject S] [--apply]
                                           puts a message in the approval queue; a person approves it in the app
  send --user-id ID --message M [--send]   sends one Telegram message now (typed confirmation required)

Add --json to any command for raw JSON output.

Safety rules built in:
  - Writes need --apply. A real send needs --send and the typed word "send".
  - `send` refuses contacts tagged do-not-contact, checks the account's remaining budget, keeps a local daily cap
    (CHAINRM_DAILY_CAP, default 15), waits at least 60 seconds after the previous send, and stops on a 429 it
    cannot clear after one wait.
  - Prefer `queue` for anything an agent drafts: API keys cannot approve queued items, so a person always does.

Env: CHAINRM_API_KEY (crm_ prefix), CHAINRM_API_BASE (default https://app.trychainrm.com/api),
     CHAINRM_DAILY_CAP, STATE_DIR (default ~/.config/outbound-playbook/state).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("CHAINRM_API_BASE", "https://app.trychainrm.com/api").rstrip("/")
MIN_GAP_S = 60
DNC_TAG = "do-not-contact"
ID_RE = re.compile(r"^-?[0-9A-Za-z_-]{1,64}$")


class ApiError(Exception):
    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {body[:300]}")
        self.status, self.body = status, body


def key() -> str:
    k = os.environ.get("CHAINRM_API_KEY", "").strip()
    if not k.startswith("crm_"):
        sys.exit("Set CHAINRM_API_KEY (a key that starts with crm_; see .env.example)")
    return k


def call(method: str, path: str, body=None, retry_429=True, **params):
    q = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    url = f"{BASE}{path}" + (f"?{q}" if q else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {key()}", "Content-Type": "application/json",
        "Accept": "application/json", "User-Agent": "outbound-playbook/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        if e.code == 429 and retry_429:
            wait = min(int(e.headers.get("Retry-After") or 30), 300)
            print(f"429 rate limited; waiting {wait}s, then one retry", file=sys.stderr)
            time.sleep(wait)
            return call(method, path, body, retry_429=False, **params)
        raise ApiError(e.code, text) from None
    except (urllib.error.URLError, TimeoutError) as e:
        raise ApiError(0, f"network error: {type(e).__name__}") from None


def out(obj, as_json: bool, lines=None) -> None:
    if as_json or lines is None:
        print(json.dumps(obj, indent=2, default=str))
    else:
        for line in lines:
            print(line)


def all_contacts(search=None, page_size=1000):
    """Every contact, all pages. The API search matches name, username and phone only, so an email search
    (anything with @) reads all contacts and filters on the email field here."""
    if search and "@" in search:
        return [c for c in all_contacts(None, page_size) if (c.get("email") or "").lower() == search.lower()]
    rows, page = [], 1
    while True:
        r = call("GET", "/contacts/crm", page=page, limit=page_size, search=search)
        rows += r.get("contacts", [])
        if not (r.get("pagination") or {}).get("hasMore"):
            return rows
        page += 1          # the API pages with page=, not offset=


def norm_id(v) -> str:
    return str(v or "").strip().lstrip("+")


def find_by_telegram_id(tid: str):
    """Return the one contact with this Telegram ID. Refuse an invalid ID or an ambiguous match."""
    t = norm_id(tid)
    if not t or not ID_RE.match(t):
        sys.exit("invalid Telegram ID")
    hits = [c for c in all_contacts() if norm_id(c.get("telegramId")) == t]
    if len(hits) > 1:
        sys.exit(f"refused: {len(hits)} contacts share Telegram ID {t}; merge them in the CRM first")
    return hits[0] if hits else None


def state_path() -> str:
    d = os.path.expanduser(os.environ.get("STATE_DIR", "~/.config/outbound-playbook/state"))
    os.makedirs(d, mode=0o700, exist_ok=True)
    return os.path.join(d, "chainrm_sends.json")


def load_send_state() -> dict:
    today = dt.date.today().isoformat()
    try:
        s = json.load(open(state_path()))
    except (OSError, ValueError):
        s = {}
    if s.get("date") != today:
        s = {"date": today, "count": 0, "last": s.get("last", 0)}
    return s


def cmd_send(a) -> None:
    if not ID_RE.match(a.user_id):
        sys.exit("invalid --user-id")
    msg = a.message.strip()
    if not msg or len(msg) > 4096:
        sys.exit("message must be 1 to 4096 characters")
    contact = find_by_telegram_id(a.user_id)
    # Fail closed: send only to people already in the CRM, so the do-not-contact check always runs.
    if contact is None:
        sys.exit("refused: no CRM contact with that Telegram ID. Add the contact first (add-contact), then send.")
    if any((t.get("name") or "").strip().lower() == DNC_TAG for t in contact.get("tags") or []):
        sys.exit(f"refused: contact is tagged {DNC_TAG}")
    cap = int(os.environ.get("CHAINRM_DAILY_CAP", "15"))
    st = load_send_state()
    remaining = (call("GET", "/settings").get("rateLimit") or {}).get("remaining")
    print(f"to: {contact.get('displayName') or 'no name'} ({a.user_id})")
    print(f"local sends today: {st['count']}/{cap}; account budget remaining: {remaining}")
    print("message:\n" + msg)
    if st["count"] >= cap:
        sys.exit("refused: local daily cap reached")
    if remaining is not None and remaining <= 0:
        sys.exit("refused: account daily budget used up")
    if not a.send:
        print("\nDRY RUN: nothing sent. Add --send to send for real.")
        return
    if input('Type "send" to send this message now: ').strip() != "send":
        sys.exit("not sent")
    gap = MIN_GAP_S - (time.time() - st.get("last", 0))
    if gap > 0:
        print(f"waiting {int(gap)}s since the previous send")
        time.sleep(gap)
    r = call("POST", "/messages/send", {"userId": a.user_id, "message": msg})
    st.update(count=st["count"] + 1, last=time.time())
    fd = os.open(state_path(), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(st, f)
    out(r, a.json, [f"sent: messageId={r.get('messageId')} to {r.get('dialogTitle')}"])


def main() -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="print raw JSON")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("whoami", "settings", "folders", "campaigns"):
        sub.add_parser(name, parents=[common])
    p = sub.add_parser("dialogs", parents=[common]); p.add_argument("--limit", type=int, default=100)
    p = sub.add_parser("contacts", parents=[common])
    p.add_argument("--search"); p.add_argument("--all", action="store_true"); p.add_argument("--limit", type=int, default=50)
    p = sub.add_parser("add-contact", parents=[common])
    for f in ("--email", "--title", "--website", "--notes", "--telegram-id"):
        p.add_argument(f)
    p.add_argument("--name", required=True); p.add_argument("--apply", action="store_true")
    p = sub.add_parser("tag", parents=[common])
    p.add_argument("--telegram-id", required=True); p.add_argument("--tag-id", required=True)
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("create-campaign", parents=[common])
    p.add_argument("--name", required=True); p.add_argument("--step", action="append", required=True)
    p.add_argument("--delay-days", type=int, default=4); p.add_argument("--apply", action="store_true")
    p = sub.add_parser("queue", parents=[common])
    p.add_argument("--recipient", required=True); p.add_argument("--body", required=True)
    p.add_argument("--channel", choices=["telegram", "email"], default="telegram"); p.add_argument("--subject")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("send", parents=[common])
    p.add_argument("--user-id", required=True); p.add_argument("--message", required=True)
    p.add_argument("--send", action="store_true")
    a = ap.parse_args()

    try:
        if a.cmd == "whoami":
            out(call("GET", "/agent/whoami"), True)
        elif a.cmd == "settings":
            out(call("GET", "/settings"), True)
        elif a.cmd == "dialogs":
            r = call("GET", "/dialogs", limit=min(a.limit, 5000))
            out(r, a.json, [f'{d.get("id"):>16}  unread={d.get("unreadCount", 0):<4} {d.get("title", "")}'
                            for d in r.get("dialogs", [])])
        elif a.cmd == "folders":
            r = call("GET", "/dialogs/folders")
            out(r, a.json, [f'{f.get("id"):>4}  {f.get("title")}  chats={len(f.get("includePeers") or [])}'
                            for f in r.get("folders", [])])
        elif a.cmd == "contacts":
            if a.all or (a.search and "@" in a.search):
                rows = all_contacts(a.search)
                r = {"contacts": rows, "total": len(rows)}
            else:
                r = call("GET", "/contacts/crm", page=1, limit=a.limit, search=a.search)
            out(r, a.json, [f'{c.get("displayName", ""):<30} @{c.get("username") or "-":<20} '
                            f'{c.get("email") or "":<30} tags={[t.get("name") for t in c.get("tags") or []]}'
                            for c in r.get("contacts", [])])
        elif a.cmd == "add-contact":
            body = {k: v for k, v in {"displayName": a.name, "email": a.email, "jobTitle": a.title,
                                      "website": a.website, "notes": a.notes, "telegramId": a.telegram_id}.items() if v}
            if a.email and all_contacts(a.email):
                sys.exit(f"exists: a contact with {a.email} is already in the CRM (no duplicate created)")
            if not a.apply:
                out({"dry_run": True, "would_post": "/contacts/crm", "body": body}, True)
                return
            out(call("POST", "/contacts/crm", body), True)
        elif a.cmd == "tag":
            if not ID_RE.match(a.tag_id or ""):
                sys.exit("invalid --tag-id")
            c = find_by_telegram_id(a.telegram_id)
            if not c:
                sys.exit("no contact with that telegramId")
            # Write to the matched contact's own ID, never the raw argument.
            path = f"/contacts/{urllib.parse.quote(norm_id(c.get('telegramId')), safe='')}/tags"
            ids = sorted({t["id"] for t in c.get("tags") or [] if t.get("id")} | {a.tag_id})
            # PUT replaces the whole tag set, so send the existing tags plus the new one.
            if not a.apply:
                out({"dry_run": True, "would_put": path, "body": {"tagIds": ids}}, True)
                return
            out(call("PUT", path, {"tagIds": ids}), True)
        elif a.cmd == "campaigns":
            r = call("GET", "/campaigns")
            out(r, a.json, [f'{c.get("id")}  {c.get("status"):<10} {c.get("name")}  recipients={len(c.get("recipients") or [])} '
                            f'replied={c.get("repliedCount")} rate={c.get("responseRate")}%' for c in r.get("campaigns", [])])
        elif a.cmd == "create-campaign":
            if len(a.step) > 5:
                sys.exit("ChainBD allows up to 5 messages in a sequence")
            msgs = [{"message": s, "delayDays": 0 if i == 0 else a.delay_days} for i, s in enumerate(a.step)]
            body = {"name": a.name, "messages": msgs}
            if not a.apply:
                out({"dry_run": True, "would_post": "/campaigns", "body": body}, True)
                return
            out(call("POST", "/campaigns", body), True)     # created as a draft; nothing sends
        elif a.cmd == "queue":
            item = {"channel": a.channel, "recipient": a.recipient, "body": a.body}
            if a.channel == "telegram":
                item["preSendCheck"] = "no_reply_since"     # the send is cancelled if they reply after queueing
            else:
                if not a.subject:
                    sys.exit("email items need --subject")
                item["subject"] = a.subject
            if not a.apply:
                out({"dry_run": True, "would_post": "/outreach/queue", "body": {"items": [item]}}, True)
                return
            out(call("POST", "/outreach/queue", {"items": [item]}), True)
        elif a.cmd == "send":
            cmd_send(a)
    except ApiError as e:
        hint = {401: "key wrong or revoked, or the Telegram session ended",
                403: "missing scope or plan limit; read the message", 429: "rate limited; slow down"}.get(e.status, "")
        sys.exit(f"ChainBD error {e}{' (' + hint + ')' if hint else ''}")


if __name__ == "__main__":
    main()
