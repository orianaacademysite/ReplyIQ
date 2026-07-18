"""
Prometheus-compatible metrics for ReplyIQ.
Tracks email processing, AI call latency, queue depth, and error rates.
"""
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import APIRouter

router = APIRouter(tags=["Monitoring"])

# ── Counters ──
emails_processed_total = Counter(
    "replyiq_emails_processed_total",
    "Total emails processed",
    ["user_id", "path"]  # path: faq_auto, summarize_reply, summary_only
)

ai_calls_total = Counter(
    "replyiq_ai_calls_total",
    "Total AI API calls made",
    ["service", "status"]  # service: gemini, huggingface, local_template | status: success, error
)

errors_total = Counter(
    "replyiq_errors_total",
    "Total processing errors",
    ["component"]  # component: classifier, summarizer, reply_generator, validator
)

# ── Histograms ──
ai_call_latency_seconds = Histogram(
    "replyiq_ai_call_latency_seconds",
    "AI call latency in seconds",
    ["service"],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0]
)

email_processing_latency_seconds = Histogram(
    "replyiq_email_processing_latency_seconds",
    "Total email processing pipeline latency",
    ["path"],
    buckets=[1.0, 5.0, 10.0, 30.0, 60.0]
)

# ── Gauges ──
queue_depth = Gauge(
    "replyiq_queue_depth",
    "Current number of tasks in the queue",
    ["queue_name"]
)


@router.get("/metrics")
def metrics_endpoint():
    """Expose Prometheus metrics at /metrics."""
    from fastapi.responses import Response
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
