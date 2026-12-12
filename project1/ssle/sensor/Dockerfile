FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir flask requests

COPY temp.py .

CMD ["python", "temp.py"]
