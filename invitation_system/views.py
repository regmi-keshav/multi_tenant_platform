from rest_framework import generics, status
from rest_framework.response import Response
from .models import Tenant, Invitation, UserTenant
from rest_framework.views import APIView
from .utils import send_invitation_email
from .serializers import (
    InvitationCreateSerializer, 
    AcceptInvitationSerializer, 
    TenantCreateSerializer, 
    CancelInvitationSerializer,
    RegisterSerializer,
)
from rest_framework.permissions import IsAuthenticated, AllowAny
from permissions.decorators import check_permission




class RegisterView(generics.CreateAPIView):
    """Allows new users to register."""
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class TenantCreateAPIView(generics.CreateAPIView):
    # queryset = Tenant.objects.all()
    # serializer_class = TenantCreateSerializer

    """Allows authenticated users to create a tenant. They become its admin."""
    queryset = Tenant.objects.all()
    serializer_class = TenantCreateSerializer
    permission_classes = [IsAuthenticated]


class InvitationCreateView(generics.CreateAPIView):
    """
    API view to create a new invitation.
    Only authenticated users (tenant admins) can create invitations.
    """
    queryset = Invitation.objects.all()
    serializer_class = InvitationCreateSerializer
    permission_classes = [IsAuthenticated]  # Remove IsTenantAdmin here

    @check_permission(product="core", feature="invitation", permission="create")
    def post(self, request, *args, **kwargs):
        # Use the default post behavior with perform_create handling the save
        return super().post(request, *args, **kwargs)

    def perform_create(self, serializer):
        invitation = serializer.save()
        send_invitation_email(invitation)


class AcceptInvitationView(generics.GenericAPIView):
    """
    API endpoint to accept an invitation by token and set username & password.
    Open to anyone with a valid invitation token.
    """
    serializer_class = AcceptInvitationSerializer
    permission_classes = [AllowAny]  # No authentication required to accept invitation

    def post(self, request, *args, **kwargs):
        token = kwargs.get('token')
        serializer = self.get_serializer(data=request.data, context={'token': token})
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        invitation = serializer.validated_data['invitation']
        tenant = invitation.tenant
        user_tenant = UserTenant.objects.get(user=user, tenant=tenant)

        return Response({
            "message": "Invitation accepted successfully.",
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "tenant": tenant.name,
            "role": user_tenant.role,
        }, status=status.HTTP_200_OK)


class CancelInvitationView(APIView):
    """
    Cancel a pending invitation by ID.
    Only authenticated users can cancel.
    """
    permission_classes = [IsAuthenticated]

    @check_permission(product="core", feature="invitation", permission="cancel")
    def post(self, request, invitation_id, *args, **kwargs):
        serializer = CancelInvitationSerializer(
            data=request.data,
            context={
                "request": request,
                "invitation_id": invitation_id
            }
        )
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "Invitation cancelled successfully."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
