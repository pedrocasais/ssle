FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir requests

COPY attacker.py .

CMD ["python", "attacker.py"]
