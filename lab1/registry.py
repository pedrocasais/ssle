from flask import Flask, request, jsonify
import random, requests, time, threading


app = Flask(__name__)
registry = {}


@app.route("/register", methods=["POST"])
def regist():
    data = request.get_json()
    name, url = data.get("name"), data.get("url")
    # registry[name] = {"url": url}
    registry.setdefault(name, [])
    registry[name].append({"url": url})

    return jsonify({"message": f"{name} registed"}), 200


@app.route("/unregister", methods=["DELETE"])
def unregist():
    data = request.get_json()
    name, url = data.get("name"), data.get("url")
    registry[name] = [i for i in registry[name] if i["url"] != url]
    if len(registry[name]) == 0:
        del registry[name]
    return jsonify({"message": f"{name} deleted"}), 200


@app.route("/services", methods=["GET"])
def services():
    return jsonify(list(registry.keys())), 200


def load_balancer(name):
    return random.choice(registry.get(name))


@app.route("/services/<name>", methods=["GET"])
def get_service(name):
    if name not in registry:
        return jsonify({"message": "unknown"}), 200
    return jsonify(load_balancer(name)), 200


# TODO: Health Checking
# The registry can periodically check whether a service is still alive. If not, it removes it from the directory.


def health_check():
    while 1:
        for i in registry:
            for j in registry[i]:
                try:
                    res = requests.head(j.get("url"), timeout=5)
                    if res.status_code >= 400:
                        requests.delete(
                            "http://127.0.0.0:5000/unregister",
                            json={"name": i, "url": j.get("url")},
                        )
                except Exception as e:
                    return jsonify({"error": str(e)}), 500
        time.sleep(5)

if __name__ == "__main__":
    thread = threading.Thread(target=health_check, daemon=True)
    thread.start()

    app.run(port=5000)
