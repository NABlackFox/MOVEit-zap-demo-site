"""
ShareBox Upload - a tiny file-drop page for the OpenSSL class demo (port 5002)

It plays the part of the file-transfer SERVER. Files you upload are saved,
exactly as received, in the folder  server_uploads/  next to this script.
In the demo, reading that folder stands in for an attacker who has broken
into the server (as happened to MOVEit in 2023) and copied the stored files.

Training use only. It listens on 127.0.0.1 (localhost) only.
Never change the host to 0.0.0.0 and never put real files in it.
"""
import os

from flask import Flask, abort, redirect, render_template_string, request, send_from_directory
from werkzeug.utils import secure_filename

HERE = os.path.dirname(os.path.abspath(__file__))
UPLOADS = os.path.join(HERE, "server_uploads")
os.makedirs(UPLOADS, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB is plenty for a demo

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ShareBox Upload - training app</title>
<link rel="stylesheet" href="/static/style.css">
</head>
<body>
<header><strong>ShareBox</strong><nav><a href="/">Upload and files</a></nav></header>
<div class="banner info">Upload edition - for the OpenSSL encryption demo only</div>

<h2>Send a file</h2>
<form method="post" action="/upload" enctype="multipart/form-data">
  <input type="file" name="file" required>
  <button type="submit">Upload</button>
</form>
{% if msg %}<div class="ok">{{ msg }}</div>{% endif %}

<h2>Files stored on the server</h2>
<table>
  <tr><th>Name</th><th>Size (bytes)</th><th></th></tr>
  {% for name, size in files %}
  <tr><td>{{ name }}</td><td>{{ size }}</td><td><a href="/download/{{ name }}">Download</a></td></tr>
  {% else %}
  <tr><td colspan="3">No files yet.</td></tr>
  {% endfor %}
</table>
<p>Stored in: <code>{{ folder }}</code></p>
<hr>
<small>Fictional training app for an OpenSSL class demo. Runs on 127.0.0.1 only. Do not deploy.</small>
</body>
</html>
"""


def stored_files():
    names = sorted(os.listdir(UPLOADS))
    return [(n, os.path.getsize(os.path.join(UPLOADS, n))) for n in names
            if os.path.isfile(os.path.join(UPLOADS, n))]


@app.route("/")
def home():
    return render_template_string(PAGE, files=stored_files(), folder=UPLOADS,
                                  msg=request.args.get("msg"))


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    name = secure_filename(f.filename) if f else ""
    if not name:
        return redirect("/?msg=No file chosen.")
    # The server stores the bytes exactly as it receives them.
    # If the sender encrypted the file first, the server never sees the content.
    f.save(os.path.join(UPLOADS, name))
    return redirect(f"/?msg=Uploaded {name}")


@app.route("/download/<name>")
def download(name):
    name = secure_filename(name)
    if not name or not os.path.isfile(os.path.join(UPLOADS, name)):
        abort(404)
    return send_from_directory(UPLOADS, name, as_attachment=True)


PORT = int(os.environ.get("SHAREBOX_UPLOAD_PORT", "5002"))

if __name__ == "__main__":
    print(f"\n*** ShareBox UPLOAD edition: http://127.0.0.1:{PORT} ***")
    print(f"*** Uploaded files are stored in: {UPLOADS}")
    print("*** Training use only. Bound to localhost. Press Ctrl+C to stop. ***\n")
    app.run(host="127.0.0.1", port=PORT, debug=False)
