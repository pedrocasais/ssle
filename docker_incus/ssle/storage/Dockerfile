FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir flask requests prometheus-flask-exporter

COPY db.py .

EXPOSE 5002

CMD ["python", "db.py"]
