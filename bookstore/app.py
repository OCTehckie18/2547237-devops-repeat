"""Online bookstore - small Flask app used for the Kubernetes practical."""
import os
import socket

from flask import Flask, jsonify

app = Flask(__name__)

BOOKS = [
    {"id": 1, "title": "The Phoenix Project", "author": "Gene Kim", "price": 499},
    {"id": 2, "title": "The DevOps Handbook", "author": "Gene Kim et al.", "price": 599},
    {"id": 3, "title": "Kubernetes in Action", "author": "Marko Luksa", "price": 699},
]


def settings():
    pw = os.getenv("DB_PASSWORD", "")
    return {
        "app_mode": os.getenv("APP_MODE", "development"),
        "welcome_message": os.getenv("WELCOME_MESSAGE", "Welcome to the Bookstore"),
        "db_password_set": bool(pw),          # the secret value itself is never shown
        "pod": socket.gethostname(),
    }


@app.route("/")
def index():
    s = settings()
    rows = "".join(
        f"<tr><td>{b['id']}</td><td>{b['title']}</td><td>{b['author']}</td><td>Rs. {b['price']}</td></tr>"
        for b in BOOKS
    )
    return f"""<!doctype html><html><head><title>Bookstore</title>
<style>body{{font-family:Arial;margin:40px}}table{{border-collapse:collapse}}td,th{{border:1px solid #999;padding:6px 12px}}
.box{{background:#eef;padding:12px;margin:12px 0;border-radius:6px}}</style></head><body>
<h1>{s['welcome_message']}</h1>
<div class="box"><b>Mode (ConfigMap):</b> {s['app_mode']}<br>
<b>DB password loaded (Secret):</b> {'yes' if s['db_password_set'] else 'no'}<br>
<b>Served by pod:</b> {s['pod']}</div>
<table><tr><th>ID</th><th>Title</th><th>Author</th><th>Price</th></tr>{rows}</table>
</body></html>"""


@app.route("/books")
def books():
    return jsonify(BOOKS)


@app.route("/config")
def config():
    return jsonify(settings())


@app.route("/health")
def health():
    return jsonify(status="ok")
