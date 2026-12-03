from rest_framework.throttling import ScopedRateThrottle


class AnalyzeRateThrottle(ScopedRateThrottle):
    """Rate limiter dedicado ao endpoint de análise de IA."""

    scope = "analyze"
