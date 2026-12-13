from flask import Flask, request, jsonify, send_from_directory
import sqlite3
import os
import requests
import time
import hmac

app = Flask(__name__)
REGISTRY_URL = os.getenv("REGISTRY_URL", "http://127.0.0.1:5000")
SERVICE_NAME = "storage_service"
DB = os.getenv("DB_PATH", "data.db")
DB_PORT = int(os.getenv("DB_PORT", "5002"))
SERVICE_URL = os.getenv("DB_URL", f"127.0.0.1:{DB_PORT}")


API_KEY = os.getenv("API_KEY")


def check_key():
    key = request.headers.get("X-API-Key", "")
    return bool(API_KEY) and hmac.compare_digest(key, API_KEY)


def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS temperatures ( 
                 id INTEGER PRIMARY KEY AUTOINCREMENT, 
                 device_id TEXT, 
                 temperature REAL, 
                 timestamp DATETIME DEFAULT CURRENT_TIMESTAMP 
                 )""")
    conn.commit()
    conn.close()


@app.route("/store", methods=["POST"])
def store():
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "body must be JSON"}), 400

    device_id = data.get("device_id")
    if not isinstance(device_id, str) or not device_id:
        return jsonify({"error": "device_id is required"}), 400

    try:
        temp = float(data["temp"])
    except KeyError:
        return jsonify({"error": "temp is required"}), 400
    except (TypeError, ValueError):
        return jsonify({"error": "temp must be a number"}), 400

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "INSERT INTO temperatures (device_id, temperature) VALUES (?, ?)",
        (device_id, temp),
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "stored"}), 200


@app.route("/temp/<device_id>", methods=["GET"])
def get_temp(device_id):
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT temperature, timestamp FROM temperatures WHERE device_id = ? ORDER BY timestamp",
        (device_id,),).fetchall()

    # rows = conn.execute(
    #    f"SELECT temperature, timestamp FROM temperatures WHERE device_id = '{device_id}' ORDER BY timestamp").fetchall()
    conn.close()
    if not rows:
        return jsonify({"error": f"no data for {device_id}"}), 404

    return jsonify({"device_id": device_id, "readings": [{"temperature": t, "timestamp": ts} for t, ts in rows], }), 200


@app.route("/stats", methods=["GET"])
def stats():
    conn = sqlite3.connect(DB)
    row = conn.execute(
        "SELECT AVG(temperature), MIN(temperature), MAX(temperature), COUNT(*) FROM temperatures"
    ).fetchone()
    conn.close()
    return jsonify({"avg": row[0], "min": row[1], "max": row[2], "count": row[3]})


@app.route("/admin/purge", methods=["DELETE"])
def admin_purge():
    if not check_key():
        return jsonify({"error": "unauthtorized"}), 401

    conn = sqlite3.connect(DB)
    conn.execute("DELETE FROM temperatures")
    conn.commit()
    conn.close()
    return jsonify({"status": "purged"}), 200


@app.route("/export", methods=["GET"])
def export():
    name = request.args.get("file", "report.txt")
    return send_from_directory(os.path.join(app.root_path, "exports"), name)


@app.route("/health", methods=["GET"])
def health():
    try:
        conn = sqlite3.connect(DB)
        conn.execute("SELECT 1")
        conn.close()
        return jsonify({"status": "ok"}), 200
    except sqlite3.Error as e:
        return jsonify({"status": "error", "detail": str(e)}), 503

# TODO: Access Control
#       Access Control
# Manage who can read/write data (authentication & authorization).


def register():
    while 1:
        try:
            r = requests.post((REGISTRY_URL+"/register"),
                              json={"name": SERVICE_NAME, "url": SERVICE_URL}, timeout=5)
            r.raise_for_status()
            break
        except requests.RequestException as e:
            print(f"Error in register: {e}. Trying again in 5 sec...")
            time.sleep(5)

# def verify_identity():


if __name__ == "__main__":
    init_db()
    register()
    app.run(host="0.0.0.0", port=DB_PORT)
