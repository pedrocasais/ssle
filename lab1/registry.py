from flask import Flask, request, jsonify
import random
import requests
import time
import threading
import os
import subprocess

app = Flask(__name__)
REGISTRY_PORT = int(os.getenv("REGISTRY_PORT", "5000"))
REGISTRY_URL = os.getenv("REGISTRY_URL", f"http://127.0.0.1:{REGISTRY_PORT}")
registry = {}


@app.route("/register", methods=["POST"])
def regist():
    data = request.get_json()
    name, url = data.get("name"), data.get("url")

    if not name or not url:
        return jsonify({"message": "name and url required"}), 404

    # registry[name] = {"url": url}
    data = registry.setdefault(name, [])
    if any(i["url"] == url for i in data):
        return jsonify({"message": f"{name} already registered"}), 200
    if url.startswith("http://"):
        data.append({"url": url})
    else:
        data.append({"url": "http://"+url})

    return jsonify({"message": f"{name} registed"}), 200


@app.route("/unregister", methods=["DELETE"])
def unregist():
    data = request.get_json()
    name, url = data.get("name"), data.get("url")

    if not name or not url:
        return jsonify({"message": "name and url required"}), 404

    if not registry.get(name):
        return jsonify({"message": "unknown"}), 404

    if not url.startswith("http://"):
        url = "http://"+url

    registry[name] = [i for i in registry[name] if i["url"] != url]

    if len(registry[name]) == 0:
        del registry[name]

    return jsonify({"message": f"{name} unresgitered"}), 200


@app.route("/services", methods=["GET"])
def services():
    return jsonify(list(registry.keys())), 200


def load_balancer(name):
    return random.choice(registry.get(name))


@app.route("/services/<name>", methods=["GET"])
def get_service(name):
    if not registry.get(name):
        return jsonify({"message": f"unknown service {name}"}), 404
    return jsonify(load_balancer(name)), 200


# TODO: Health Checking
# The registry can periodically check whether a service is still alive. If not, it removes it from the directory.
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


def health_check():
    while 1:
        for name in list(registry):
            for service in list(registry[name]):
                url = service.get("url")
                try:
                    res = requests.get(
                        url + "/health",
                        timeout=5)
                    res.close()
                    print(f"[ONLINE] {name} - {url}")
                except requests.RequestException:
                    print(f"[OFFLINE] {name} - {url}")
                    requests.delete(
                        (REGISTRY_URL+"/unregister"),
                        json={"name": name, "url": url},
                        timeout=5,
                    )
        time.sleep(5)


@app.route("/ping", methods=["GET"])
def ping():
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.run(["ping", "-c", "1", host],
                         capture_output=True, text=True, timeout=5)
    return out.stdout, 200


if __name__ == "__main__":
    thread = threading.Thread(target=health_check, daemon=True)
    thread.start()

    app.run(host="0.0.0.0", port=REGISTRY_PORT)
