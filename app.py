"""Chai Stall - web ordering application (Flask + PostgreSQL)."""
import os
import time

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "chaistall"),
    "user": os.getenv("DB_USER", "chai"),
    "password": os.getenv("DB_PASSWORD", "chai"),
}

SEED_MENU = [
    ("Masala Chai", 20.0),
    ("Ginger Chai", 25.0),
    ("Samosa", 15.0),
]


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def init_db(retries=15, delay=2):
    """Create tables and seed the menu; retry until the DB container is ready."""
    for attempt in range(retries):
        try:
            with get_conn() as conn, conn.cursor() as cur:
                cur.execute(
                    """CREATE TABLE IF NOT EXISTS menu (
                           id SERIAL PRIMARY KEY,
                           name TEXT UNIQUE NOT NULL,
                           price NUMERIC(8,2) NOT NULL)"""
                )
                cur.executemany(
                    "INSERT INTO menu (name, price) VALUES (%s, %s) "
                    "ON CONFLICT (name) DO NOTHING",
                    SEED_MENU,
                )
                cur.execute(
                    """CREATE TABLE IF NOT EXISTS orders (
                           id SERIAL PRIMARY KEY,
                           customer TEXT NOT NULL,
                           menu_id INTEGER NOT NULL REFERENCES menu(id),
                           quantity INTEGER NOT NULL CHECK (quantity > 0),
                           created_at TIMESTAMP NOT NULL DEFAULT NOW())"""
                )
            return
        except psycopg2.OperationalError:
            if attempt == retries - 1:
                raise
            time.sleep(delay)


@app.route("/")
def index():
    return jsonify(app="Chai Stall", status="running")


@app.route("/health")
def health():
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
        return jsonify(status="ok", database="connected")
    except psycopg2.Error as exc:
        return jsonify(status="error", database=str(exc)), 503


@app.route("/menu", methods=["GET"])
def list_menu():
    with get_conn() as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute("SELECT id, name, price::float AS price FROM menu ORDER BY id")
        return jsonify(cur.fetchall())


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}
    customer, menu_id, qty = data.get("customer"), data.get("menu_id"), data.get("quantity", 1)
    if not customer or not isinstance(menu_id, int) or not isinstance(qty, int) or qty < 1:
        return jsonify(error="customer, menu_id (int) and quantity (>=1) are required"), 400
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO orders (customer, menu_id, quantity) VALUES (%s, %s, %s) RETURNING id",
                (customer, menu_id, qty),
            )
            order_id = cur.fetchone()[0]
    except psycopg2.errors.ForeignKeyViolation:
        return jsonify(error="unknown menu_id"), 404
    return jsonify(id=order_id, customer=customer, menu_id=menu_id, quantity=qty), 201


@app.route("/orders", methods=["GET"])
def list_orders():
    with get_conn() as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(
            """SELECT o.id, o.customer, m.name AS item, o.quantity,
                      (m.price * o.quantity)::float AS total
               FROM orders o JOIN menu m ON m.id = o.menu_id ORDER BY o.id"""
        )
        return jsonify(cur.fetchall())


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
