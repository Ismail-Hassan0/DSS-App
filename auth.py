"""
auth.py - tiny local account store for the DSS login screen (no UI code here).

Accounts live in `users.json` next to this file. Passwords are never stored in
clear text: PBKDF2-HMAC-SHA256 with a random salt per user.
NOTE: this is a simple demo-grade store. On hosts with an ephemeral disk
(e.g. Streamlit Community Cloud) accounts reset on redeploy.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import tempfile
from pathlib import Path

USERS_FILE = Path(__file__).with_name("users.json")
ITERATIONS = 200_000
MIN_PASSWORD = 6
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")


def _load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return {}


def _save(path: Path, users: dict) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)
    os.replace(tmp, path)  # atomic: never leaves a half-written file


def _hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS).hex()


def normalize(email: str) -> str:
    return (email or "").strip().lower()


def valid_email(email: str) -> bool:
    return bool(_EMAIL.match(normalize(email)))


def create_user(company: str, email: str, password: str, path: Path | None = None):
    """-> (user dict, None) on success or (None, error message)."""
    path = path or USERS_FILE
    email, company = normalize(email), (company or "").strip()
    if not company:
        return None, "Please enter your company name."
    if not valid_email(email):
        return None, "Please enter a valid email address."
    if len(password or "") < MIN_PASSWORD:
        return None, f"Password must be at least {MIN_PASSWORD} characters."
    users = _load(path)
    if email in users:
        return None, "An account with this email already exists - please sign in."
    salt = secrets.token_bytes(16)
    users[email] = {"company": company, "salt": salt.hex(), "hash": _hash(password, salt)}
    _save(path, users)
    return {"email": email, "company": company}, None


def check_login(email: str, password: str, path: Path | None = None):
    """-> (user dict, None) on success or (None, error message)."""
    path = path or USERS_FILE
    email = normalize(email)
    rec = _load(path).get(email)
    # same message for "unknown email" and "wrong password" (do not reveal which emails exist)
    bad = "Email or password is not correct."
    if not rec:
        _hash(password or "", b"\x00" * 16)  # keep timing similar
        return None, bad
    ok = hmac.compare_digest(_hash(password or "", bytes.fromhex(rec["salt"])), rec["hash"])
    return ({"email": email, "company": rec["company"]}, None) if ok else (None, bad)
