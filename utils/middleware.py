import uuid
from django.http import HttpRequest
from contextvars import ContextVar

trace_context = ContextVar("trace_id", default=None)
service_context = ContextVar("service_name", default=None)

class TraceIDMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest):
        # Generate or get trace_id
        trace_id = request.headers.get("X-Trace-ID", str(uuid.uuid4()))
        request.trace_id = trace_id
        trace_context.set(trace_id)

        # Determine service based on path prefix
        if request.path.startswith("/api/auth"):
            service = "auth_service"
        elif request.path.startswith("/api/invitations"):
            service = "invitation_service"
        else:
            service = "general_service"
        request.service_name = service
        service_context.set(service)

        response = self.get_response(request)

        # Add trace_id header in response for tracking
        response["X-Trace-ID"] = trace_id
        return response