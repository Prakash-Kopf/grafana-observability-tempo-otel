import logging
from flask import Flask
from opentelemetry import trace, metrics
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter

OTEL_COLLECTOR_ENDPOINT = "http://otel-collector:4318"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---- Traces ----
tracer_provider = TracerProvider()
tracer_provider.add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter(endpoint=f"{OTEL_COLLECTOR_ENDPOINT}/v1/traces"))
)
trace.set_tracer_provider(tracer_provider)
tracer = trace.get_tracer(__name__)

# ---- Metrics ----
metric_reader = PeriodicExportingMetricReader(
    OTLPMetricExporter(endpoint=f"{OTEL_COLLECTOR_ENDPOINT}/v1/metrics")
)
meter_provider = MeterProvider(metric_readers=[metric_reader])
metrics.set_meter_provider(meter_provider)
meter = metrics.get_meter(__name__)
request_counter = meter.create_counter("http_requests_total", description="Total requests", unit="1")

# ---- Flask App ----
app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)

@app.route("/")
def hello():
    with tracer.start_as_current_span("hello-span"):
        request_counter.add(1, {"endpoint": "/"})
        logger.info("Hello World log emitted from Flask app")
        return "Hello, World! (Check Grafana for traces, metrics & logs)"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

