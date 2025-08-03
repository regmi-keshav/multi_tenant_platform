import logging
from .middleware import trace_context, service_context

class TraceIDLogFilter(logging.Filter):
    def filter(self, record):
        try:
            record.trace_id = trace_context.get() or ""
        except LookupError:
            record.trace_id = ""

        try:
            record.service = service_context.get() or ""
        except LookupError:
            record.service = ""

        # Only allow logs if service is known (prevents general_service/default pollution)
        return record.service in ["auth_service", "invitation_service"]
