#!/usr/bin/env python3
import re
import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)

PAGE = """
<!doctype html>
<title>Only .txt shall pass</title>
<style>
  body { font-family: monospace; background:#0d1117; color:#c9d1d9; padding:2rem; }
  h1 { color:#58a6ff; }
  input { width:300px; padding:6px; }
  button { padding:6px 12px; }
  pre { background:#161b22; padding:1rem; border-radius:6px; white-space:pre-wrap; }
  .note { color:#8b949e; font-size:0.9em; }
</style>
<h1>Only .txt shall pass</h1>
<p class="note">Upload a text file to view its details.</p>
<form method="POST" enctype="multipart/form-data">
  <input type="file" name="text_file" accept=".txt,text/plain" required>
  <button type="submit">View details</button>
</form>
{% if filename %}
<p class="note">Uploaded file: <code>{{ filename }}</code></p>
{% endif %}
{% if output is not none %}
<pre>{{ output }}</pre>
{% endif %}
"""

ALLOWED_PREFIX = re.compile(r"^[a-zA-Z0-9._-]+\.txt")
MAX_UPLOAD_BYTES = 1024


def looks_safe(filename: str) -> bool:
    return bool(ALLOWED_PREFIX.match(filename))


@app.route("/", methods=["GET", "POST"])
def index():
    output = None
    filename = None
    if request.method == "POST":
        upload = request.files.get("text_file")
        filename = upload.filename if upload else ""
        if not upload or not looks_safe(filename):
            output = "Error: Must be a valid .txt file"
        else:
            try:
                content = upload.read(MAX_UPLOAD_BYTES + 1)
                if len(content) > MAX_UPLOAD_BYTES:
                    output = "Error: upload is too large"
                else:
                    cmd = f"echo Uploaded: {filename}"
                    result = subprocess.run(
                        cmd, shell=True, capture_output=True, text=True, timeout=5
                    )
                    output = (
                        f"Filename: {filename}\n"
                        f"Size: {len(content)} bytes\n"
                        f"Content type: {upload.mimetype or 'unknown'}\n\n"
                        f"Contents:\n{content.decode('utf-8', errors='replace')}\n\n"
                        + result.stdout + result.stderr
                    )
            except Exception as e:
                output = f"Error: {e}"
    return render_template_string(PAGE, output=output, filename=filename)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
