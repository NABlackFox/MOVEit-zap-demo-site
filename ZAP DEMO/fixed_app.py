"""
ShareBox - FIXED edition (port 5001)

Same pages as vulnerable_app.py, with each flaw closed:

  1. Login        -> parameterised query + hashed passwords
  2. File search  -> parameterised query (the LIKE pattern is a bound value)
  3. Admin page   -> role comes only from the server-side session; any
                     client-supplied X-User-Role header is rejected (400)

Extra hardening so ZAP's passive scan is quieter: security headers,
HttpOnly/SameSite cookie, CSRF token on the login form, generic errors.

Still a training app: it listens on 127.0.0.1 only. Do not deploy it.
"""
import logging
import secrets
import os
import sqlite3

from flask import Flask, abort, redirect, render_template_string, request, session
from werkzeug.security import check_password_hash

from common import HERE, LAYOUT, init_db

DB = f"{HERE}/sharebox_fixed.db"

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict")
log = logging.getLogger("sharebox")

# Headers that only a trusted internal component may set. A browser or a tool
# like ZAP must never be able to set them, so we refuse any request that has one.
INTERNAL_HEADERS = ("X-User-Role",)


def page(body, **ctx):
    return render_template_string(
        LAYOUT,
        body=body,
        edition="FIXED",
        edition_note="FIXED edition - same pages, flaws closed",
        banner_class="fixed",
        user=session.get("user"),
        role=session.get("role"),
        **ctx,
    )


# ---------------------------------------------------------------------------
# FIX 3a: header validation - reject client-supplied internal headers
# ---------------------------------------------------------------------------
@app.before_request
def reject_spoofed_headers():
    for h in INTERNAL_HEADERS:
        if h in request.headers:
            log.warning("Rejected request with client-supplied %s header", h)
            abort(400, description=f"{h} may not be set by the client.")


@app.after_request
def security_headers(resp):
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self'; "
        "frame-ancestors 'none'; form-action 'self'"
    )
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.errorhandler(400)
def bad_request(e):
    return page(f'<h2>Bad request</h2><div class="err">{e.description}</div>'), 400


@app.errorhandler(500)
def server_error(e):
    # Generic message: no SQL text or database error reaches the visitor.
    return page('<h2>Something went wrong</h2><div class="err">Please try again.</div>'), 500


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


@app.route("/")
def home():
    return page(
        "<h1>Welcome to ShareBox</h1>"
        "<p>A pretend file-transfer portal. Browse the "
        '<a href="/files">public files</a>, or <a href="/login">log in</a>.</p>'
    )


# ---------------------------------------------------------------------------
# FIX 1: parameterised login query + password hashes
# ---------------------------------------------------------------------------
LOGIN_FORM = """
<h2>Log in</h2>
<form method="post" action="/login">
  <input type="hidden" name="csrf_token" value="{{ token }}">
  <label>Username <input name="username"></label><br><br>
  <label>Password <input name="password" type="password"></label><br><br>
  <button type="submit">Log in</button>
</form>
"""


def login_form(extra=""):
    return page(render_template_string(LOGIN_FORM, token=csrf_token()) + extra)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return login_form()

    if request.form.get("csrf_token") != session.get("csrf"):
        abort(400, description="Missing or wrong CSRF token.")

    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # FIXED: the ? placeholder sends username as DATA, never as SQL code.
    # "admin' --" is now just a strange username that does not exist.
    conn = sqlite3.connect(DB)
    row = conn.execute(
        "SELECT username, password, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    conn.close()

    if row and check_password_hash(row[1], password):
        session.clear()
        session["user"], session["role"] = row[0], row[2]
        return redirect("/files")
    return login_form('<div class="err">Wrong username or password.</div>'), 401


# ---------------------------------------------------------------------------
# FIX 2: parameterised search query
# ---------------------------------------------------------------------------
@app.route("/files")
def files():
    q = request.args.get("q", "")

    # FIXED: the whole LIKE pattern is a bound parameter.
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT name, owner, size_kb, uploaded FROM files "
        "WHERE is_public = 1 AND name LIKE ? ORDER BY name",
        (f"%{q}%",),
    ).fetchall()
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
# FIX 3b: authorisation from the server-side session only
# ---------------------------------------------------------------------------
@app.route("/admin")
def admin():
    # FIXED: the role is what the server stored at login. Headers are ignored
    # (and X-User-Role is already rejected by reject_spoofed_headers above).
    role = session.get("role")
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
PORT = int(os.environ.get("SHAREBOX_PORT", "5001"))

if __name__ == "__main__":
    init_db(DB, hashed_passwords=True)
    print(f"\n*** ShareBox FIXED edition: http://127.0.0.1:{PORT} ***")
    print("*** Training use only. Bound to localhost. Press Ctrl+C to stop. ***\n")
    # Hide the framework and Python version from the Server response header.
    from werkzeug.serving import WSGIRequestHandler
    WSGIRequestHandler.server_version = "ShareBox"
    WSGIRequestHandler.sys_version = ""
    app.run(host="127.0.0.1", port=PORT, debug=False)
