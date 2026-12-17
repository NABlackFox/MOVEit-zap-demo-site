# Class demo: finding MOVEit-style flaws with OWASP ZAP

This guide walks through a 10 to 15 minute demo: scan the vulnerable ShareBox site with ZAP, show the alerts, prove the header flaw by hand, then scan the fixed edition and show the alerts are gone.

> Only scan the two ShareBox apps on your own machine (127.0.0.1). Scanning any other site without written permission is illegal in most countries and breaks university rules.

> **Main reference.** As Tutorial 9 asks, every ZAP step below follows the official **ZAP User Guide** (the tool's manual at https://www.zaproxy.org/docs/desktop/). Each step has a 📖 line that names the manual page it comes from, with a number that matches the **References** list at the end (IEEE style). Use the same pages as the references in your report.

**Background, one paragraph for the slide.** In May 2023 the Cl0p group exploited CVE-2023-34362 in MOVEit Transfer, a managed file-transfer product, and stole data from thousands of organisations. Public write-ups describe two weaknesses working together: the web app trusted certain HTTP request headers to decide what a request was allowed to do, and an SQL query built from user input let attackers run their own SQL. ShareBox reproduces those two *classes* of flaw in a harmless toy app [1], [2].

---

## 1. Before class (5 minutes, all inside the Kali VM)

Everything runs **inside your Kali Linux VM**: the ShareBox site and ZAP. ZAP talks to the site over `127.0.0.1` inside the VM, so nothing is exposed to the network. Full setup steps are in the README; in short:

1. Copy `zap-demo-site` into your Kali home folder (download the zip in Kali's browser, or use a VirtualBox shared folder and copy it out).
2. One time only: `sudo apt update && sudo apt install -y python3-venv zaproxy` [3], [4]
3. Terminal 1: `cd ~/zap-demo-site && sh run_vulnerable.sh` → http://127.0.0.1:5000
4. Terminal 2: `cd ~/zap-demo-site && sh run_fixed.sh` → http://127.0.0.1:5001
5. Open both URLs in Firefox inside Kali to check they load (red banner = vulnerable, green = fixed).
6. Start ZAP: `zaproxy &` or *Applications → Web Application Analysis → zaproxy*. When it asks about persisting the session, choose **No, I do not want to persist this session**. If ZAP offers add-on updates, you can skip them for the demo.

> 📖 **ZAP manual:** Getting Started [5]; Persist Session dialog [6].

Tips:
- Give the VM at least 4 GB of RAM; ZAP is a Java app and gets slow with less.
- ZAP's own proxy uses port 8080. That does not clash with 5000 or 5001.
- ZAP's **Launch Browser** (Manual Explore) opens Firefox or Chrome already wired through ZAP. On Kali, Firefox is the one to pick (Quick Start, *Manual Explore* [7]).
- Do not use the Kali VM's IP address (e.g. `10.0.2.15`) as the target. The site only answers on `127.0.0.1`, which is on purpose.

---

## 2. Show the flaws by hand first (2 minutes, optional but good)

In the browser on http://127.0.0.1:5000:

- **Search SQL injection:** go to *Public files*, search `brochure` (1 file). Then search `' OR 1=1 --`. Six files appear, including the `_PRIVATE` ones. Search a single `'` and the page shows the raw SQL error and the query, which is exactly what ZAP will spot.
- **Login SQL injection:** on *Log in*, type username `admin' --` and any password. You are signed in as admin.
- **Header trust:** click *Log out*, then *Admin*. You get **403 - admins only**. Remember this; we bypass it with ZAP in step 5.

---

## 3. Spider the vulnerable site

1. In ZAP, open the **Quick Start** tab → **Automated Scan**.
2. URL to attack: `http://127.0.0.1:5000`
3. Tick **Use traditional spider**. Leave the **Use ajax spider** / **Use modern spider** option off; this site has no JavaScript, so the traditional spider finds everything.
4. Click **Attack**. ZAP first spiders (crawls) the site, then runs the active scan automatically.

> 📖 **ZAP manual:** Quick Start, *Automated Scan* [7]. The manual explains each option on this screen: *URL to attack*, *Use traditional spider* and *Use modern spider*.

If you prefer to show the two stages separately (good for explaining):

1. Browse to http://127.0.0.1:5000 once through ZAP (Quick Start → **Manual Explore** → Launch Browser), or just type the URL in the Automated Scan box and run it once.
2. In the **Sites** tree on the left, right-click `http://127.0.0.1:5000` → **Attack → Spider…** → **Start Scan**.
3. Show the **Spider** tab: it finds `/`, `/files`, `/login` (GET and the POST form), `/admin`, `/logout` and `/static/style.css`.
4. Show the **Alerts** tab already filling in from the **passive scan**: missing security headers and so on. Passive scanning only *looks* at traffic; it sends nothing extra.

> 📖 **ZAP manual:** Spider [8] and Spider dialog [9]; Sites tab [10]; Passive Scan [11].

## 4. Active scan the vulnerable site

1. Right-click `http://127.0.0.1:5000` in the Sites tree → **Attack → Active Scan…** → **Start Scan**.
2. It takes about 1 to 3 minutes. Show the **Active Scan** tab progress, and explain that ZAP is now *sending attack payloads* to every parameter (this is why you only do it with permission).
3. Open the **Alerts** tab.

> 📖 **ZAP manual:** Active Scan [12]; Alerts [13]. The Active Scan page says active scanning "is an attack on those targets" and "you should NOT use it on web applications that you do not own."

### Alerts you should see on the vulnerable edition (port 5000)

These came from a real ZAP 2.16 scan of this app:

| Risk | Alert | Where | Links to |
|---|---|---|---|
| 🔴 High | **SQL Injection - SQLite** | `/login` → `username` and `password`; `/files` → `q` | Flaws 1 and 2 |
| 🟠 Medium | Absence of Anti-CSRF Tokens | `/login` form | Hardening |
| 🟠 Medium | Content Security Policy (CSP) Header Not Set | all pages | Hardening |
| 🟠 Medium | Missing Anti-clickjacking Header | all pages | Hardening |
| 🟡 Low | Server Leaks Version Information via "Server" HTTP Response Header Field | all pages | Hardening |
| 🟡 Low | X-Content-Type-Options Header Missing | all pages | Hardening |
| 🔵 Info | Authentication Request Identified, User Agent Fuzzer, User Controllable HTML Element Attribute | various | Informational |

Click the **SQL Injection - SQLite** alert and show:

- **Attack:** `'` (a single quote).
- **Evidence:** `[SQLITE_ERROR] SQL error or missing database`, the database error the page printed.
- Open the **Response** tab for that alert: the page shows the error and the full SQL query with the quote inside it. That is proof the input was pasted into the SQL text.

Exact counts can differ slightly between ZAP versions, but the High SQL injection alert on all three parameters is the one that matters.

Each alert has its own page in the ZAP manual with a description, the risk, and ZAP's recommended solution: SQL Injection [14], CSP Header Not Set [15], Missing Anti-clickjacking Header [16], X-Content-Type-Options Header Missing [17], Server Leaks Version Information [18], Absence of Anti-CSRF Tokens [19]. Quote the *Solution* from the alert page in your report, and compare it with the fix in section 6.

---

## 5. The flaw ZAP does NOT find on its own: the trusted header

Point this out to the class: **the active scan did not raise any alert for `/admin`.** Scanners are good at injection, but they don't know that `X-User-Role` is a header the app trusts, so this business-logic flaw needs a human tester. This is exactly the kind of flaw that was part of the MOVEit chain. We use ZAP's manual tools to prove it.

1. Go to the **History** tab and find `GET http://127.0.0.1:5000/admin` (status **403**). If it's not there, open http://127.0.0.1:5000/admin through ZAP's browser first.
2. Right-click it → **Open/Resend with Request Editor…** (or **Open in Requester Tab…**).
3. In the request headers, add one new line just under the `Host:` line:

   ```
   X-User-Role: admin
   ```

   Make sure there is no `Cookie:` line that already logs you in as admin (delete it if you logged in earlier).
4. Click **Send**.
5. The **Response** shows **200 OK** and "Access granted (role = admin)" with the user list. You are in the admin area without logging in.

Explain why: the developer assumed only an internal proxy would set `X-User-Role`, but the server never checks who set it. Anything the client sends, including every header, is under the attacker's control.

> 📖 **ZAP manual:** History tab [20]; Manual Request Editor dialog [21] ("resend an existing HTTP request after making any changes to it"); Requester tab [22] ("Open in Requester Tab…").

(Optional extra: you can show the same thing with **Breakpoints**: set a break on all requests, open `/admin` in ZAP's browser, add the header in the paused request, and continue. 📖 Breakpoints [23].)

---

## 6. Show the fixes (before and after)

### Scan the fixed edition

1. Repeat steps 3 and 4 with `http://127.0.0.1:5001`.
2. Expected alerts on the fixed edition (from a real ZAP 2.16 scan):

| Risk | Alert |
|---|---|
| 🔵 Info | Authentication Request Identified |
| 🔵 Info | Session Management Response Identified (appears on some runs) |
| 🔵 Info | User Agent Fuzzer |
| 🔵 Info | User Controllable HTML Element Attribute (Potential XSS) |

No SQL injection, no missing headers, no CSRF alert. Only informational notes remain, which are not vulnerabilities.

3. Repeat step 5 against `http://127.0.0.1:5001/admin` with `X-User-Role: admin`. The response is now **400 Bad Request: "X-User-Role may not be set by the client."**
4. In the browser, try `admin' --` on the fixed login page: "Wrong username or password." Search `' OR 1=1 --`: 0 files found.

This is ZAP's "retest" idea: scan again after fixing and check the alert is gone. 📖 Active Scan [12]; Alerts [13].

### What changed in the code

Open `vulnerable_app.py` and `fixed_app.py` side by side (or `git diff --no-index vulnerable_app.py fixed_app.py`).

**Fix 1 and 2: parameterised queries.** The SQL text and the user's data travel separately, so the data can never become SQL code.

```python
# BEFORE (vulnerable): input is glued into the SQL string
sql = f"SELECT ... WHERE username = '{username}' AND password = '{password}'"
conn.execute(sql)

# AFTER (fixed): ? placeholder, value passed as a parameter
conn.execute("SELECT username, password, role FROM users WHERE username = ?", (username,))
```

```python
# BEFORE
f"... WHERE is_public = 1 AND name LIKE '%{q}%'"
# AFTER
conn.execute("... WHERE is_public = 1 AND name LIKE ?", (f"%{q}%",))
```

The fixed login also stores **password hashes** (`generate_password_hash` / `check_password_hash`) instead of plain text, and errors show a generic message instead of the SQL.

**Fix 3: header validation and server-side authorisation.**

```python
# BEFORE (vulnerable): whatever the client claims is believed
role = request.headers.get("X-User-Role") or session.get("role")

# AFTER (fixed), part a: refuse any request that carries the internal header
@app.before_request
def reject_spoofed_headers():
    for h in INTERNAL_HEADERS:          # ("X-User-Role",)
        if h in request.headers:
            abort(400, description=f"{h} may not be set by the client.")

# AFTER (fixed), part b: the role comes only from the server-side session set at login
role = session.get("role")
```

In a real system that does need such a header from a reverse proxy, the proxy must strip any copy the client sent and add its own, and the app must only accept it from the proxy's address. The safest rule is still: never make security decisions from data the client can change.

These fixes match the *Solution* on ZAP's SQL Injection alert page [14] ("Do not create dynamic SQL queries using simple string concatenation" and use parameterised queries) and the OWASP SQL Injection Prevention Cheat Sheet [24].

**Hardening that cleared the Medium and Low alerts:** `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, a `Server` header without version numbers, a CSRF token on the login form, and `HttpOnly` + `SameSite=Strict` on the session cookie.

---

## 7. Wrap-up talking points

- **Passive vs active scanning:** passive watches traffic and finds missing headers; active sends attacks and found the SQL injection.
- **Scanners miss logic flaws:** the header trust bug needed manual testing with the Request Editor.
- **Fixes map to OWASP Top 10 2021:** A03 Injection (parameterised queries), A01 Broken Access Control (server-side authorisation, header validation), A05 Security Misconfiguration (headers) [25], [26], [27].
- **MOVEit lesson:** two "small" mistakes, trusting a header and building SQL from strings, combined into one of the biggest data breaches of 2023. Patch fast, and test your own apps with tools like ZAP before attackers do.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Address already in use` on port 5000 | Another copy is still running: close it, or use another port: `SHAREBOX_PORT=5050 .venv/bin/python vulnerable_app.py` |
| `externally-managed-environment` error | You ran `pip install` on Kali's system Python. Use `sh run_vulnerable.sh`, which uses `.venv` |
| `No module named venv` / `ensurepip is not available` | `sudo apt install -y python3-venv`, then delete the `.venv` folder and start again |
| `Permission denied` running `./run_vulnerable.sh` | Run it as `sh run_vulnerable.sh` |
| Site won't start from a `/media/sf_...` folder | Copy the folder into your Kali home folder and run it from there |
| ZAP finds only `/` | Make sure **Use traditional spider** is ticked, and the URL has `http://` |
| No SQL injection alert | Check the active scan finished (100%), and that you scanned port 5000, not 5001 |
| `/admin` still 403 after adding the header | Check the spelling `X-User-Role: admin`, one header per line, and that you sent it to port 5000 |
| Want a clean slate | Stop the app with Ctrl+C and start it again; the database is recreated |

---

## References

Accessed 16 Dec. 2026. The ZAP pages [5]–[23] are the official ZAP User Guide, the tool's manual, and are the main reference for this demo.

[1] NIST National Vulnerability Database, "CVE-2023-34362 Detail," 2023. [Online]. Available: https://nvd.nist.gov/vuln/detail/CVE-2023-34362

[2] Cybersecurity and Infrastructure Security Agency (CISA) and FBI, "#StopRansomware: CL0P Ransomware Gang Exploits CVE-2023-34362 MOVEit Vulnerability," Advisory AA23-158A, Jun. 2023. [Online]. Available: https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-158a

[3] Kali Linux, "zaproxy," *Kali Linux Tools*. [Online]. Available: https://www.kali.org/tools/zaproxy/

[4] Python Software Foundation, "venv — Creation of virtual environments," *Python 3 Documentation*. [Online]. Available: https://docs.python.org/3/library/venv.html

[5] ZAP Dev Team, "Getting Started," *ZAP*. [Online]. Available: https://www.zaproxy.org/getting-started/

[6] ZAP Dev Team, "Persist Session dialog," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/ui/dialogs/persistsession/

[7] ZAP Dev Team, "Quick Start," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/quick-start/

[8] ZAP Dev Team, "Spider," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/spider/

[9] ZAP Dev Team, "Spider dialog," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/spider/dialog/

[10] ZAP Dev Team, "Sites tab," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/ui/tabs/sites/

[11] ZAP Dev Team, "Passive Scan," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/start/features/pscan/

[12] ZAP Dev Team, "Active Scan," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/start/features/ascan/

[13] ZAP Dev Team, "Alerts," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/start/features/alerts/

[14] ZAP Dev Team, "SQL Injection (alert 40018)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/40018/

[15] ZAP Dev Team, "Content Security Policy (CSP) Header Not Set (alert 10038)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10038/

[16] ZAP Dev Team, "Anti-clickjacking Header (alert 10020)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10020/

[17] ZAP Dev Team, "X-Content-Type-Options Header Missing (alert 10021)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10021/

[18] ZAP Dev Team, "HTTP Server Response Header (alert 10036)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10036/

[19] ZAP Dev Team, "Absence of Anti-CSRF Tokens (alert 10202)," *ZAP Alert Details*. [Online]. Available: https://www.zaproxy.org/docs/alerts/10202/

[20] ZAP Dev Team, "History tab," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/ui/tabs/history/

[21] ZAP Dev Team, "Manual Request Editor dialog," *ZAP User Guide* (Requester add-on). [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/requester/dialogs/

[22] ZAP Dev Team, "Requester Tab," *ZAP User Guide* (Requester add-on). [Online]. Available: https://www.zaproxy.org/docs/desktop/addons/requester/tab/

[23] ZAP Dev Team, "Breakpoints," *ZAP User Guide*. [Online]. Available: https://www.zaproxy.org/docs/desktop/start/features/breakpoints/

[24] OWASP Foundation, "SQL Injection Prevention Cheat Sheet," *OWASP Cheat Sheet Series*. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html

[25] OWASP Foundation, "A03:2021 – Injection," *OWASP Top 10:2021*. [Online]. Available: https://owasp.org/Top10/A03_2021-Injection/

[26] OWASP Foundation, "A01:2021 – Broken Access Control," *OWASP Top 10:2021*. [Online]. Available: https://owasp.org/Top10/A01_2021-Broken_Access_Control/

[27] OWASP Foundation, "A05:2021 – Security Misconfiguration," *OWASP Top 10:2021*. [Online]. Available: https://owasp.org/Top10/A05_2021-Security_Misconfiguration/
