# ShareBox: a deliberately vulnerable practice site for OWASP ZAP

> ## ⚠️ WARNING: DO NOT DEPLOY
> `vulnerable_app.py` is **insecure on purpose**. It is for a classroom demo on your own computer only.
> - It listens on **127.0.0.1 (localhost) only**. Do not change the host to `0.0.0.0` and do not put it on a server, a cloud VM, a shared lab network or the internet.
> - Do not put real usernames, passwords or files in it. All the data in it is made up.
> - Only scan it, and the fixed version, with ZAP. Never point ZAP at a site you do not own or have written permission to test.

ShareBox is a fictional file-transfer portal. It has the same **classes** of flaw that made the 2023 MOVEit Transfer breach (CVE-2023-34362) possible, rebuilt from scratch in a tiny Flask app. It does not use any of MOVEit's real code, URLs, header names or branding.

| # | Flaw class | Where | What goes wrong |
|---|---|---|---|
| 1 | SQL injection (string-built query) | `POST /login` | `admin' --` as the username logs you in as admin with any password |
| 2 | SQL injection (string-built query) | `GET /files?q=` | `' OR 1=1 --` lists the PRIVATE files as well as the public ones |
| 3 | Trusting a client-supplied HTTP header | `GET /admin` | Sending `X-User-Role: admin` opens the admin page without logging in |

There are two editions with the same pages, so you can show before and after:

| Edition | File | URL |
|---|---|---|
| Vulnerable (red banner) | `vulnerable_app.py` | http://127.0.0.1:5000 |
| Fixed (green banner) | `fixed_app.py` | http://127.0.0.1:5001 |

## Run it on Kali Linux (VirtualBox) - recommended for class

Run the site **inside the Kali VM**, the same machine as ZAP. ZAP then scans `127.0.0.1` inside the VM, and the site is never exposed on your home or campus network.

### 1. Get the folder into Kali

Pick whichever is easiest:

- **Download inside Kali:** open the Kali browser, log in to Claude, and download `zap-demo-site.zip` from the project files. Then:
  ```sh
  cd ~/Downloads && unzip zap-demo-site.zip && cd zap-demo-site
  ```
- **VirtualBox shared folder:** in VirtualBox, *Devices → Shared Folders → Shared Folders Settings*, add the folder that holds `zap-demo-site.zip`, tick *Auto-mount*. In Kali it appears under `/media/sf_<name>` (you may need `sudo usermod -aG vboxsf $USER` and a reboot once). **Copy it into your home folder** before running, so the database is not written to the shared folder:
  ```sh
  cp /media/sf_<name>/zap-demo-site.zip ~ && cd ~ && unzip zap-demo-site.zip && cd zap-demo-site
  ```
- **Drag and drop / USB:** also fine, as long as the files end up in your Kali home folder.

### 2. Python setup (one time)

Kali already has Python 3. It blocks `pip install` into the system Python (`externally-managed-environment` error), so the start scripts make a private virtual environment in `.venv` for you. You only need the venv package:

```sh
sudo apt update && sudo apt install -y python3-venv
```

### 3. Start the site

```sh
cd ~/zap-demo-site
sh run_vulnerable.sh        # vulnerable edition -> http://127.0.0.1:5000
```

Open a **second terminal** for the fixed edition:

```sh
cd ~/zap-demo-site
sh run_fixed.sh             # fixed edition -> http://127.0.0.1:5001
```

The first start takes about 20 seconds while it installs Flask into `.venv`; later starts are instant. Use `sh run_...sh` (not `./run_...sh`) so it works even if the file lost its "executable" permission when copied. Leave both terminals open during the demo; **Ctrl+C** stops a site.

Check in Firefox inside Kali: http://127.0.0.1:5000 (red banner) and http://127.0.0.1:5001 (green banner).

### 4. ZAP on Kali

ZAP is usually already installed on Kali. If not:

```sh
sudo apt install -y zaproxy
zaproxy &          # or: Applications menu -> Web Application Analysis -> zaproxy
```

Then follow **ZAP_DEMO_GUIDE.md**, using `http://127.0.0.1:5000` and `http://127.0.0.1:5001` as the targets.

Manual setup instead of the scripts (if you prefer):

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python vulnerable_app.py
```

## Run it on Windows or macOS (without the VM)

You need Python 3.9 or newer. On Windows, double-click `run_vulnerable.bat` (and `run_fixed.bat`). On macOS, run `sh run_vulnerable.sh` and `sh run_fixed.sh`.

Each start creates a fresh SQLite database (`sharebox_*.db`), so you can scan, break things and restart for a clean demo. Stop the app with **Ctrl+C**.

**Port 5000 already in use?** (macOS uses it for AirPlay Receiver.) Pick another port; the host stays localhost:

```sh
SHAREBOX_PORT=5050 .venv/bin/python vulnerable_app.py   # Kali / macOS / Linux
set SHAREBOX_PORT=5050 && py vulnerable_app.py         # Windows cmd
```

Made-up logins, if you want to log in normally: `admin / S3cretAdm1n!`, `alice / alice2026`, `bob / bobpass`.

## Files

| File | What it is |
|---|---|
| `vulnerable_app.py` | The insecure edition. Each flaw is marked `VULNERABLE` in the code |
| `fixed_app.py` | The same app with each flaw closed. Each fix is marked `FIXED` |
| `common.py` | Fake seed data and the page layout |
| `static/style.css` | Styling |
| `ZAP_DEMO_GUIDE.md` | Step-by-step class demo with ZAP, each step linked to the official ZAP manual |
| `ZAP_REPORT_SAMPLE.md` | Sample report section on ZAP, citing the ZAP manual (IEEE style) |
| `run_*.sh` / `run_*.bat` | One-command start scripts (Linux and macOS / Windows) |

See **[ZAP_DEMO_GUIDE.md](ZAP_DEMO_GUIDE.md)** for the demo.
