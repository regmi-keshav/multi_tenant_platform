from rest_framework import generics
from .serializers import (
    RegisterSerializer,
    TenantCreateSerializer
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from invitation_system.models import Tenant


class RegisterView(generics.CreateAPIView):
    """Allows new users to register."""
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class TenantCreateAPIView(generics.CreateAPIView):
    """Allows authenticated users to create a tenant. They become its admin."""
    queryset = Tenant.objects.all()
    serializer_class = TenantCreateSerializer
    permission_classes = [IsAuthenticated]


