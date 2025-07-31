from rest_framework import generics, status
from rest_framework.response import Response
from .models import Tenant, Invitation
from rest_framework.views import APIView
from .serializers import InvitationCreateSerializer, AcceptInvitationSerializer, TenantCreateSerializer
from .utils import send_invitation_email


class TenantCreateAPIView(generics.CreateAPIView):
    queryset = Tenant.objects.all()
    serializer_class = TenantCreateSerializer

class InvitationCreateView(generics.CreateAPIView):
    """
    API view to create a new invitation.
    Sets status to 'pending' and generates token automatically.
    """
    queryset = Invitation.objects.all()
    serializer_class = InvitationCreateSerializer

    def perform_create(self, serializer):
        invitation = serializer.save()  # Save the invitation
        send_invitation_email(invitation)  # Send the email


class AcceptInvitationView(generics.GenericAPIView):
    """
    API endpoint to accept an invitation using a token and set a password.
    """
    serializer_class = AcceptInvitationSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response({
            "message": "Invitation accepted successfully.",
            "user_id": user.id,
            "email": user.email,
        }, status=status.HTTP_200_OK)
    