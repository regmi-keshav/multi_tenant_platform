import logging
from datetime import datetime, timedelta
from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse

logger = logging.getLogger('service_circuit_breaker')

class ExternalServiceCircuitBreakerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

        # Load monitored endpoints from settings
        self.monitored_endpoints = getattr(settings, "CIRCUIT_BREAKER_MONITORED_ENDPOINTS", {})

        self.failure_threshold = getattr(settings, "CIRCUIT_BREAKER_FAILURE_THRESHOLD", 3)
        self.time_window_seconds = getattr(settings, "CIRCUIT_BREAKER_TIME_WINDOW_SECONDS", 60)
        self.circuit_open_seconds = getattr(settings, "CIRCUIT_BREAKER_OPEN_SECONDS", 120)

    def __call__(self, request):
        service_name = self._get_monitored_service(request.path)

        if service_name:
            status_key = self._circuit_status_key(service_name)

            if cache.get(status_key) == "open":
                logger.warning(f"Circuit OPEN for '{service_name}'. Blocking request to {request.path}")
                return JsonResponse(
                    {
                        "detail": f"{service_name.title()} service is temporarily unavailable due to repeated failures. Circuit is open."
                    },
                    status=503
                )

        response = self.get_response(request)

        if service_name and response.status_code >= 500:
            self._record_failure(service_name)

        return response

    def _get_monitored_service(self, path):
        """Return the service name if the path is being monitored."""
        for endpoint_prefix, service_name in self.monitored_endpoints.items():
            if path.startswith(endpoint_prefix):
                return service_name
        return None

    def _circuit_status_key(self, service):
        return f"circuit_breaker:{service}:status"

    def _failure_list_key(self, service):
        return f"circuit_breaker:{service}:failures"

    def _record_failure(self, service):
        failure_list_key = self._failure_list_key(service)
        status_key = self._circuit_status_key(service)

        now = datetime.utcnow()
        failure_times = cache.get(failure_list_key, [])

        # Filter out old entries
        recent_failures = [
            t for t in failure_times
            if (now - datetime.fromisoformat(t)).total_seconds() <= self.time_window_seconds
        ]

        recent_failures.append(now.isoformat())
        cache.set(failure_list_key, recent_failures, timeout=self.time_window_seconds)

        if len(recent_failures) >= self.failure_threshold:
            cache.set(status_key, "open", timeout=self.circuit_open_seconds)
            cache.delete(failure_list_key)
            logger.error(f"Circuit OPENED for '{service}' due to {len(recent_failures)} failures in {self.time_window_seconds} seconds.")
