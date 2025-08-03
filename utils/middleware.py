import uuid
from django.http import HttpRequest
from contextvars import ContextVar

trace_context = ContextVar("trace_id", default=None)
service_context = ContextVar("service_name", default=None)

class TraceIDMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest):
        trace_id = request.headers.get("X-Trace-ID", str(uuid.uuid4()))
        trace_context.set(trace_id)
        request.trace_id = trace_id

        # Set service only for known paths
        if request.path.startswith("/api/auth"):
            service_context.set("auth_service")
        elif request.path.startswith("/api/invitations"):
            service_context.set("invitation_service")
        # Else: don't set service_context

        response = self.get_response(request)
        response["X-Trace-ID"] = trace_id
        return response
