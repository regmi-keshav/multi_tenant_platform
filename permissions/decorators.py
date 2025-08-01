from functools import wraps
from rest_framework.response import Response
from rest_framework import status
from invitation_system.models import UserTenant
from .matrix import PERMISSION_MATRIX


def check_permission(product: str, feature: str, permission: str):
    """
    Decorator to check if a user has a specific permission
    on a product-feature combination, based on their role in the tenant.
    Compatible with class-based views.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(self, request, *args, **kwargs):
            user = request.user

            # Check for authentication
            if not user or not user.is_authenticated:
                return Response({"detail": "Authentication credentials were not provided."},
                                status=status.HTTP_401_UNAUTHORIZED)

            # Get tenant_id from request.data, request.query_params or kwargs
            tenant_id = (
                request.data.get('tenant') or
                request.query_params.get('tenant') or
                kwargs.get('tenant_id')
            )

            if not tenant_id:
                return Response({"detail": "Tenant ID is required."},
                                status=status.HTTP_400_BAD_REQUEST)

            try:
                user_tenant = UserTenant.objects.get(user=user, tenant_id=tenant_id)
            except UserTenant.DoesNotExist:
                return Response({"detail": "User does not belong to the tenant."},
                                status=status.HTTP_403_FORBIDDEN)

            role = user_tenant.role

            # Check permission in the matrix
            allowed_permissions = (
                PERMISSION_MATRIX
                .get(product, {})
                .get(feature, {})
                .get(role, [])
            )

            if permission not in allowed_permissions:
                return Response({
                    "detail": f"Permission denied: '{role}' cannot perform '{permission}' on '{feature}' in '{product}'."
                }, status=status.HTTP_403_FORBIDDEN)

            # All checks passed
            return view_func(self, request, *args, **kwargs)

        return _wrapped_view
    return decorator
