import logging
from .middleware import trace_context, service_context

class TraceIDLogFilter(logging.Filter):
    def filter(self, record):
        record.trace_id = trace_context.get() or "-"
        record.service = service_context.get() or "general_service"
        return True