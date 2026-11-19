FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir requests prometheus_client 

COPY prometheus.py .

EXPOSE 8000

CMD ["python", "prometheus.py"]
