from flask import Flask, request, jsonify
import requests
import time
import os
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
SERVICE_NAME = "ingestion_service"
INGESTION_PORT = int(os.getenv("INGESTION_PORT", "5001"))
SERVICE_URL = os.getenv("INGESTION_URL", f"127.0.0.1:{INGESTION_PORT}")
REGISTRY_URL = os.getenv("REGISTRY_URL", "http://127.0.0.1:5000")

metrics = PrometheusMetrics(app)


@app.route("/ingest", methods=["POST"])
def ingest():
    data = request.get_json()
    try:
        storage = discover("storage_service")
        res = requests.post((storage+"/store"),
                            json=data, timeout=5)
        return jsonify({"stored": res.ok}), res.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def register():
    while 1:
        try:
            res = requests.post(
                (REGISTRY_URL+"/register"),
                json={"name": SERVICE_NAME, "url": SERVICE_URL},
                timeout=5
            )
            res.raise_for_status()
            break
        except requests.RequestException as e:
            print(f"Error in register: {e}\n. Trying again in 5 sec...")
            time.sleep(5)


def discover(name):
    r = requests.get(f"{REGISTRY_URL}/services/{name}", timeout=5)
    r.raise_for_status()
    return r.json()["url"]


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    register()
    app.run(host="0.0.0.0", port=INGESTION_PORT)
