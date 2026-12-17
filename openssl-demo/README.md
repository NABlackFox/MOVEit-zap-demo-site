# OpenSSL client-side encryption demo

Classroom demo for control #2 of our MOVEit white paper: encrypt a file on the sender's computer before it is uploaded, so a server break-in only yields unreadable data.

**Start here: [OPENSSL_DEMO_GUIDE.md](OPENSSL_DEMO_GUIDE.md)**

| File | What it is |
|---|---|
| `OPENSSL_DEMO_GUIDE.md` | Step-by-step class demo (about 10 minutes) on Kali |
| `upload_app.py` | ShareBox Upload: a tiny file-drop site on http://127.0.0.1:5002. Stores uploads in `server_uploads/` |
| `run_upload.sh` / `run_upload.bat` | Start the upload site (Kali/macOS, Windows) |
| `full_demo.sh` | Plan B: runs every step by itself, pausing between steps. `--no-pause` for a quick self-test |
| `sample/payroll_Q4.csv` | Fake payroll file to encrypt |
| `REPORT_SECTION_SAMPLE.md` | Model write-up of the OpenSSL control for the white paper, referenced to the OpenSSL manual |

Quick start on Kali:

```sh
cd ~/openssl-demo
sh run_upload.sh            # terminal 1, leave running
sh full_demo.sh             # terminal 2, or follow the guide by hand
```

Main reference for the commands: the official OpenSSL manual (https://docs.openssl.org/3.5/man1/), cited step by step in the guide.

Needs `openssl` and `curl` (both on Kali by default) and `python3-venv` for the site. The site is bound to 127.0.0.1 only; do not deploy it or change the host. All data is made up.
