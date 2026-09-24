import requests, random, time

DEVICE_ID = "sensor-001"
INGESTION_URL = "http://127.0.0.1:5001/ingest"


def send_temp():
    while 1:
        temp = round(random.uniform(20.0, 30.0), 2)
        # print(temp)
        payload = {"device_id": DEVICE_ID, "temp": temp}

        try:
            requests.post(INGESTION_URL, json=payload)
            print("SENT ->", payload)
        except Exception as e:
            print("Error: ", e)
        time.sleep(5)


if __name__ == "__main__":
    send_temp()
