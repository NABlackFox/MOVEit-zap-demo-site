"""
ShareBox - VULNERABLE edition (port 5000)

!!! WARNING !!!
This app is DELIBERATELY INSECURE. It exists only to show how OWASP ZAP finds
flaws in a classroom demo. It listens on 127.0.0.1 only. Never deploy it,
never change the host to 0.0.0.0, and never put real data in it.

Flaws on purpose (same CLASSES of flaw as the 2023 MOVEit Transfer case,
CVE-2023-34362, but none of MOVEit's real code, endpoints or names):

  1. SQL injection in the login form      -> /login   (string-built query)
  2. SQL injection in the file search     -> /files?q= (string-built query)
  3. Trusting a client-supplied header    -> /admin   (X-User-Role: admin)

Plus some missing hardening that ZAP's passive scan will flag
(no security headers, cookie without HttpOnly/SameSite, verbose DB errors).
"""
import os
import sqlite3

from flask import Flask, redirect, render_template_string, request, session
from markupsafe import escape

from common import HERE, LAYOUT, init_db

DB = f"{HERE}/sharebox_vulnerable.db"

app = Flask(__name__)
app.secret_key = "dev-only-not-secret"
# Flaw (passive scan): session cookie readable by JavaScript.
app.config["SESSION_COOKIE_HTTPONLY"] = False


def page(body, **ctx):
    return render_template_string(
        LAYOUT,
        body=body,
        edition="VULNERABLE",
        edition_note="VULNERABLE edition - for ZAP practice only",
        banner_class="vuln",
        user=session.get("user"),
        role=session.get("role"),
        **ctx,
    )


def db_error_page(sql, exc):
    # Flaw: shows the raw SQL and the database error to the visitor.
    # ZAP's SQL injection rule looks for messages like this one.
    return page(
        f'<h2>Database error</h2><div class="err">'
        f"[SQLITE_ERROR] SQL error or missing database\n"
        f"sqlite3.OperationalError: {escape(str(exc))}\n\nQuery: {escape(sql)}"
        f"</div>"
    ), 500


@app.route("/")
def home():
    return page(
        "<h1>Welcome to ShareBox</h1>"
        "<p>A pretend file-transfer portal. Browse the "
        '<a href="/files">public files</a>, or <a href="/login">log in</a>.</p>'
    )


# ---------------------------------------------------------------------------
# FLAW 1: SQL injection in the login form
# ---------------------------------------------------------------------------
LOGIN_FORM = """
<h2>Log in</h2>
<form method="post" action="/login">
  <label>Username <input name="username"></label><br><br>
  <label>Password <input name="password" type="password"></label><br><br>
  <button type="submit">Log in</button>
</form>
"""


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return page(LOGIN_FORM)

    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # VULNERABLE: user input is pasted straight into the SQL text.
    # Try username:  admin' --     (any password) to log in as admin.
    sql = (
        "SELECT username, role FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    conn = sqlite3.connect(DB)
    try:
        row = conn.execute(sql).fetchone()
    except sqlite3.Error as exc:
        return db_error_page(sql, exc)
    finally:
        conn.close()

    if row:
        session["user"], session["role"] = row
        return redirect("/files")
    return page(LOGIN_FORM + '<div class="err">Wrong username or password.</div>'), 401


# ---------------------------------------------------------------------------
# FLAW 2: SQL injection in the file search
# ---------------------------------------------------------------------------
@app.route("/files")
def files():
    q = request.args.get("q", "")

    # VULNERABLE: the search term is joined into the SQL string.
    # Try q =  ' OR 1=1 --   to list the PRIVATE files too.
    sql = (
        "SELECT name, owner, size_kb, uploaded FROM files "
        f"WHERE is_public = 1 AND name LIKE '%{q}%' ORDER BY name"
    )
    conn = sqlite3.connect(DB)
    try:
        rows = conn.execute(sql).fetchall()
    except sqlite3.Error as exc:
        return db_error_page(sql, exc)
    finally:
        conn.close()

    return page(
        render_template_string(
            """
<h2>Public files</h2>
<form method="get" action="/files">
  <input name="q" value="{{ q }}" placeholder="Search file name">
  <button type="submit">Search</button>
</form>
<table>
  <tr><th>Name</th><th>Owner</th><th>Size (KB)</th><th>Uploaded</th></tr>
  {% for r in rows %}<tr>{% for c in r %}<td>{{ c }}</td>{% endfor %}</tr>{% endfor %}
</table>
<p>{{ rows|length }} file(s) found.</p>
""",
            q=q,
            rows=rows,
        )
    )


# ---------------------------------------------------------------------------
# FLAW 3: trusting a header the client controls
# ---------------------------------------------------------------------------
@app.route("/admin")
def admin():
    # VULNERABLE: the server believes whatever role the request header claims.
    # The idea was "only our internal proxy sets X-User-Role", but nothing
    # checks that, so any client can send:   X-User-Role: admin
    role = request.headers.get("X-User-Role") or session.get("role")

    if role != "admin":
        return page(
            "<h2>Admin area</h2><div class=\"err\">403 - admins only.</div>"
        ), 403

    conn = sqlite3.connect(DB)
    users = conn.execute("SELECT username, role FROM users").fetchall()
    file_count = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
    conn.close()
    return page(
        render_template_string(
            """
<h2>Admin area</h2>
<div class="ok">Access granted (role = {{ role }}).</div>
<p>Total files stored: {{ file_count }}</p>
<table><tr><th>User</th><th>Role</th></tr>
{% for u, r in users %}<tr><td>{{ u }}</td><td>{{ r }}</td></tr>{% endfor %}
</table>
""",
            role=role,
            users=users,
            file_count=file_count,
        )
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# Port can be changed (e.g. macOS uses 5000 for AirPlay). The host can NOT.
PORT = int(os.environ.get("SHAREBOX_PORT", "5000"))

if __name__ == "__main__":
    init_db(DB, hashed_passwords=False)
    print(f"\n*** ShareBox VULNERABLE edition: http://127.0.0.1:{PORT} ***")
    print("*** Training use only. Bound to localhost. Press Ctrl+C to stop. ***\n")
    # Bound to 127.0.0.1 on purpose: nobody else on the network can reach it.
    app.run(host="127.0.0.1", port=PORT, debug=False)
