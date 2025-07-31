from rest_framework import generics, status
from rest_framework.response import Response
from .models import Tenant, Invitation, UserTenant
from rest_framework.views import APIView
from .serializers import InvitationCreateSerializer, AcceptInvitationSerializer, TenantCreateSerializer, CancelInvitationSerializer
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
        token = kwargs.get('token')  # Get token from URL path param
        serializer = self.get_serializer(data=request.data, context={'token': token})
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tenant = serializer.validated_data['invitation'].tenant
        user_tenant = user.usertenant_set.get(tenant=tenant)

        return Response({
            "message": "Invitation accepted successfully.",
            "user_id": user.id,
            "email": user.email,
            "tenant": user_tenant.tenant.name,
            "role": user_tenant.role,
        }, status=status.HTTP_200_OK)



class CancelInvitationView(APIView):
    """
    Cancel a specific invitation by its ID.
    """
    def post(self, request, invitation_id, *args, **kwargs):
        serializer = CancelInvitationSerializer(
            data=request.data,
            context={
                "request": request,
                "invitation_id": invitation_id  # pass from URL to serializer
            }
        )
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "Invitation cancelled successfully."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
