FROM python:3.11-slim

WORKDIR /app

COPY app.py /app/

RUN pip install flask \
    opentelemetry-api \
    opentelemetry-sdk \
    opentelemetry-exporter-otlp \
    opentelemetry-instrumentation-flask \
    opentelemetry-instrumentation-logging

CMD ["python", "app.py"]

