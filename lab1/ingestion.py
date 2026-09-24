from flask import Flask, request, jsonify
import random, requests

app = Flask(__name__)
SERVICE_NAME = "ingestion_service"
SERVICE_URL = "127.0.0.1:5001"


@app.route("/ingest", methods=["POST"])
def ingest():
    data = request.get_json()
    print("herer:::: ", data)
    try:
        print("sdada")
        res = requests.post("http://127.0.0.1:5002/store", json=data)
        return jsonify({"stored": True}), res.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def register():
    requests.post(
        "http://127.0.0.1:5000/register",
        json={"name": SERVICE_NAME, "url": SERVICE_URL},
    )


if __name__ == "__main__":
    register()
    app.run(port=5001)
