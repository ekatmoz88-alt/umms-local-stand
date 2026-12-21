FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UMMS_MOCK_HOST=0.0.0.0 \
    UMMS_MOCK_PORT=8099 \
    UMMS_MOCK_DB_PATH=/data/mock_audit.db

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --uid 10001 --create-home app \
    && mkdir -p /data \
    && chown -R app:app /data

COPY mock_server.py ./

USER 10001:10001
EXPOSE 8099

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:8099/health', timeout=2)"

CMD ["python", "mock_server.py"]
