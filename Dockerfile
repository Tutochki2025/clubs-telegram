FROM python:3.13-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src

# expose this volume (e.g. "./space-bot/res:/app/resources")
COPY resources ./resources

CMD ["python", "src/main.py"]
