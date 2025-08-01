from rest_framework.permissions import BasePermission
from invitation_system.models import UserTenant, CustomUser, Tenant

class IsTenantAdmin(BasePermission):
    """
    Allows access only to users who are admins of the tenant
    specified in the request data under 'tenant'.
    """

    def has_permission(self, request, view):
        # Must be authenticated first
        if not request.user or not request.user.is_authenticated:
            return False

        # Extract tenant id from request data
        tenant = request.data.get('tenant')
        if not tenant:
            # No tenant info in request, deny access
            return False

        # Check if the user is admin of the tenant
        is_admin = UserTenant.objects.filter(
            user=request.user,
            tenant_id=tenant,
            role='admin'
        ).exists()

        return is_admin
