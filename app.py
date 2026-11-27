import os
import socket
import uuid
from io import BytesIO

import qrcode
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "storage", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get("QUICKSHARE_SECRET", "change-this-secret")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024 * 1024

def get_local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()

def get_files():
    files = []
    for filename in os.listdir(UPLOAD_DIR):
        path = os.path.join(UPLOAD_DIR, filename)
        if os.path.isfile(path):
            files.append({
                "name": filename.split("_", 1)[-1],
                "stored_name": filename,
                "size": os.path.getsize(path)
            })
    return sorted(files, key=lambda x: x["stored_name"], reverse=True)

@app.route("/")
def index():
    return render_template("index.html", ip=get_local_ip(), files=get_files())

@app.route("/upload", methods=["POST"])
def upload():
    count = 0
    for file in request.files.getlist("files"):
        if file and file.filename:
            name = secure_filename(file.filename)
            if name:
                stored = f"{uuid.uuid4().hex}_{name}"
                file.save(os.path.join(UPLOAD_DIR, stored))
                count += 1
    flash(f"{count} file(s) uploaded successfully." if count else "Select valid files.")
    return redirect(url_for("index"))

@app.route("/download/<path:filename>")
def download(filename):
    return send_from_directory(UPLOAD_DIR, filename, as_attachment=True)

@app.route("/qr.png")
def qr_code():
    image = qrcode.make(f"http://{get_local_ip()}:5000/")
    output = BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    return send_file(output, mimetype="image/png")

@app.route("/api/files")
def api_files():
    return jsonify(get_files())

@app.route("/health")
def health():
    return jsonify({"status": "running", "app": "QuickShare"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
