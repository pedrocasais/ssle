from flask import Flask, jsonify
import os
import requests
import time
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
ANALYTICS_PORT = int(os.getenv("ANALYTICS_PORT", "5003"))
REGISTRY_URL = os.getenv("REGISTRY_URL", "http://127.0.0.1:5000")
SERVICE_NAME = "analytics_service"
SERVICE_URL = os.getenv("ANALYTICS_URL", f"127.0.0.1:{ANALYTICS_PORT}")

metrics = PrometheusMetrics(app)


def discover(name):
    r = requests.get(f"{REGISTRY_URL}/services/{name}", timeout=5)
    r.raise_for_status()
    return r.json()["url"]


@app.route('/average', methods=['GET'])
def average_temp():
    try:
        url = discover("storage_service")
        res = requests.get(url+"/stats", timeout=5)
        res.raise_for_status()
    except requests.RequestException as e:
        return jsonify({"message": str(e)}), 404

    avg = res.json()["avg"]
    return jsonify({"average_temperature": round(avg, 2) if avg else None})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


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


if __name__ == '__main__':
    register()
    app.run(host="0.0.0.0", port=ANALYTICS_PORT)
