"""
Shared pieces for the ShareBox training app: fake seed data and HTML layout.

ShareBox is a FICTIONAL file-transfer portal made for a classroom demo of
OWASP ZAP. Every user, file and password below is made up.
"""
import os
import sqlite3

from werkzeug.security import generate_password_hash

HERE = os.path.dirname(os.path.abspath(__file__))

# Fictional seed data -------------------------------------------------------
USERS = [
    # username, password, role
    ("admin", "S3cretAdm1n!", "admin"),
    ("alice", "alice2026", "user"),
    ("bob", "bobpass", "user"),
]

FILES = [
    # name, owner, size_kb, uploaded, is_public
    ("brochure_2026.pdf", "alice", 512, "2026-11-02", 1),
    ("team_photo.jpg", "bob", 2048, "2026-11-10", 1),
    ("price_list.xlsx", "alice", 64, "2026-11-15", 1),
    ("payroll_Q4_PRIVATE.csv", "admin", 128, "2026-12-01", 0),
    ("contract_draft_PRIVATE.docx", "bob", 256, "2026-12-03", 0),
    ("server_backup_PRIVATE.zip", "admin", 9000, "2026-12-05", 0),
]


def init_db(path, hashed_passwords):
    """Create a fresh database every time the app starts."""
    if os.path.exists(path):
        os.remove(path)
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        );
        CREATE TABLE files (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            owner TEXT NOT NULL,
            size_kb INTEGER NOT NULL,
            uploaded TEXT NOT NULL,
            is_public INTEGER NOT NULL
        );
        """
    )
    for u, p, r in USERS:
        stored = generate_password_hash(p) if hashed_passwords else p
        conn.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (u, stored, r),
        )
    conn.executemany(
        "INSERT INTO files (name, owner, size_kb, uploaded, is_public) "
        "VALUES (?, ?, ?, ?, ?)",
        FILES,
    )
    conn.commit()
    conn.close()


# HTML layout ---------------------------------------------------------------
LAYOUT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ShareBox ({{ edition }}) - training app</title>
<link rel="stylesheet" href="/static/style.css">
</head>
<body>
<header>
  <strong>ShareBox</strong>
  <nav>
    <a href="/">Home</a>
    <a href="/files">Public files</a>
    <a href="/login">Log in</a>
    <a href="/admin">Admin</a>
    <a href="/logout">Log out</a>
  </nav>
</header>
<div class="banner {{ banner_class }}">{{ edition_note }}</div>
{% if user %}<p>Signed in as <b>{{ user }}</b> ({{ role }})</p>{% endif %}
{{ body | safe }}
<hr>
<small>Fictional training app for an OWASP ZAP class demo. Runs on 127.0.0.1 only. Do not deploy.</small>
</body>
</html>
"""
