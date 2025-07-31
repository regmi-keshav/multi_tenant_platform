from rest_framework import generics
from .models import Invitation
from .serializers import InvitationCreateSerializer
from .utils import send_invitation_email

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
