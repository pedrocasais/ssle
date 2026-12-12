import requests
import random
import time
import os

DEVICE_ID = "sensor-001"
INGESTION_URL = os.getenv("INGESTION_URL", "http://127.0.0.1:5001")


def send_temp():
    while 1:
        temp = round(random.uniform(20.0, 30.0), 2)
        # print(temp)
        payload = {"device_id": DEVICE_ID, "temp": temp}

        try:
            res = requests.post((INGESTION_URL+"/ingest"),
                                json=payload, timeout=5)
            res.raise_for_status()
            print("SENT ->", payload)
        except Exception as e:
            print("Error: ", e)
        time.sleep(5)


if __name__ == "__main__":
    send_temp()
