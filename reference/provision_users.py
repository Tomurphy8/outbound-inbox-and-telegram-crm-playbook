#!/usr/bin/env python3
"""Create Google Workspace mailbox users on a sending domain through the Admin SDK (Directory API).

One Workspace organisation holds every sending domain as a secondary domain. Each user is a real team member.

Usage:
  provision_users.py --domain getacme.com --users "jordan:lee,casey:park"            # dry run (default)
  provision_users.py --domain getacme.com --users "jordan:lee,casey:park" --apply    # create the users
  provision_users.py --domain getacme.com --list                                     # list users on the domain

What --apply does:
  1. Adds the domain to the organisation as a secondary domain if it is not there yet. Google then shows a
     verification TXT record in the Admin console. Add it at your DNS provider, wait, and run the command again.
  2. Creates <first>@<domain> for each user (first.last if --pattern first.last).
  3. Sets "change password at next login", so each person picks their own password on first sign-in.
  4. Writes the temporary passwords to an owner-only file (mode 600) in FLEET_STATE_DIR, outside the repo.
     Hand each password to its owner, then delete the file.

One-time setup (see docs/a3-inboxes.md):
  - A Google Cloud project owned by the organisation, with the Admin SDK API enabled.
  - A service account and its JSON key (stored outside the repo, chmod 600).
  - Admin console > Security > API controls > Domain-wide delegation: authorise the service account client ID for
      https://www.googleapis.com/auth/admin.directory.user
      https://www.googleapis.com/auth/admin.directory.domain

Env:
  GOOGLE_SA_JSON       path to the service-account key file
  GOOGLE_ADMIN_EMAIL   super-admin the service account impersonates
  FLEET_STATE_DIR      folder for the temporary password file (default ~/.config/outbound-playbook/state)

Deps: pip install google-api-python-client google-auth
"""
import argparse
import csv
import os
import re
import secrets
import string
import sys

SCOPES = [
    "https://www.googleapis.com/auth/admin.directory.user",
    "https://www.googleapis.com/auth/admin.directory.domain",
]
DOMAIN_RE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
NAME_RE = re.compile(r"^[a-z][a-z'-]{0,30}$")


def service():
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
    except ImportError:
        sys.exit("Install deps: pip install google-api-python-client google-auth")
    sa = os.environ.get("GOOGLE_SA_JSON")
    admin = os.environ.get("GOOGLE_ADMIN_EMAIL")
    if not sa or not admin:
        sys.exit("Set GOOGLE_SA_JSON and GOOGLE_ADMIN_EMAIL (see .env.example)")
    sa = os.path.expanduser(sa)
    if not os.path.isfile(sa):
        sys.exit("GOOGLE_SA_JSON does not point to a file")
    if os.stat(sa).st_mode & 0o077:
        print("WARN: the service-account key file is readable by others; run chmod 600 on it", file=sys.stderr)
    creds = service_account.Credentials.from_service_account_file(sa, scopes=SCOPES, subject=admin)
    return build("admin", "directory_v1", credentials=creds, cache_discovery=False)


def parse_users(raw: str) -> list[tuple[str, str]]:
    out = []
    for item in raw.split(","):
        first, _, last = item.strip().lower().partition(":")
        if not NAME_RE.match(first) or not NAME_RE.match(last):
            sys.exit(f"bad user entry {item!r}: use first:last with letters only")
        out.append((first, last))
    return out


def temp_password() -> str:
    alphabet = string.ascii_letters + string.digits + "-_.!"
    return "".join(secrets.choice(alphabet) for _ in range(20))


def ensure_domain(svc, domain: str, apply: bool) -> bool:
    """True when the domain is on the org and verified."""
    names = {d["domainName"]: d for d in svc.domains().list(customer="my_customer").execute().get("domains", [])}
    if domain in names:
        verified = bool(names[domain].get("verified"))
        print(f"domain on org: {domain} (verified={verified})")
        return verified
    if not apply:
        print(f"[dry-run] would add secondary domain {domain}")
        return False
    svc.domains().insert(customer="my_customer", body={"domainName": domain}).execute()
    print(f"domain added: {domain}. Add the verification TXT record Google shows, wait, then run again.")
    return False


def create_users(svc, domain: str, users, pattern: str, apply: bool) -> None:
    rows = []
    for first, last in users:
        local = first if pattern == "first" else f"{first}.{last}"
        email = f"{local}@{domain}"
        if not apply:
            print(f"[dry-run] would create {email} ({first.title()} {last.title()})")
            continue
        pw = temp_password()
        body = {
            "primaryEmail": email,
            "name": {"givenName": first.title(), "familyName": last.title()},
            "password": pw,
            "changePasswordAtNextLogin": True,
        }
        try:
            svc.users().insert(body=body).execute()
            print(f"created {email}")
            rows.append([email, pw])
        except Exception as e:  # surface duplicates and API errors per user, keep going
            print(f"SKIP {email}: {type(e).__name__}: {str(e)[:200]}")
    if rows:
        out_dir = os.path.expanduser(os.environ.get("FLEET_STATE_DIR", "~/.config/outbound-playbook/state"))
        os.makedirs(out_dir, mode=0o700, exist_ok=True)
        path = os.path.join(out_dir, f"{domain}-temp-passwords.csv")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", newline="") as f:
            csv.writer(f).writerows(rows)
        os.chmod(path, 0o600)
        print(f"temporary passwords written to {path} (mode 600). Hand them over, then delete the file.")


def list_users(svc, domain: str) -> None:
    token = None
    while True:
        resp = svc.users().list(customer="my_customer", domain=domain, maxResults=100, pageToken=token).execute()
        for u in resp.get("users", []):
            print(f'{u["primaryEmail"]}  suspended={u.get("suspended", False)}  2sv={u.get("isEnrolledIn2Sv", False)}')
        token = resp.get("nextPageToken")
        if not token:
            return


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--domain", required=True)
    ap.add_argument("--users", help='comma list of first:last, e.g. "jordan:lee,casey:park"')
    ap.add_argument("--pattern", choices=["first", "first.last"], default="first")
    ap.add_argument("--list", action="store_true")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="make changes (default is a dry run)")
    mode.add_argument("--dry-run", action="store_true", help="print the plan only (default)")
    args = ap.parse_args()

    domain = args.domain.strip().lower()
    if not DOMAIN_RE.match(domain):
        sys.exit(f"invalid domain: {domain}")
    if not args.list and not args.users:
        sys.exit("--users is required unless --list")
    users = parse_users(args.users) if args.users else []

    if not args.apply and not args.list:
        print("DRY RUN (add --apply to create)")
        for first, last in users:
            local = first if args.pattern == "first" else f"{first}.{last}"
            print(f"[dry-run] would create {local}@{domain} ({first.title()} {last.title()})")
        return

    svc = service()
    if args.list:
        list_users(svc, domain)
        return
    if ensure_domain(svc, domain, args.apply):
        create_users(svc, domain, users, args.pattern, args.apply)
    else:
        print("users not created yet: verify the domain first")


if __name__ == "__main__":
    main()
