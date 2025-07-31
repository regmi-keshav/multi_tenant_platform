from rest_framework import serializers
from django.utils import timezone
from .models import Invitation

class InvitationCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating an Invitation.
    """
    class Meta:
        model = Invitation
        fields = ['id', 'name', 'email', 'tenant', 'status', 'expiration_date', 'token']
        extra_kwargs = {
            'expiration_date': {'required': False}  
        }
        read_only_fields = ['id', 'status', 'token']

    def validate(self, data):
        email = data['email'].lower().strip()
        tenant = data['tenant']

        # Prevent duplicate active invites
        if Invitation.objects.filter(email=email, tenant=tenant, status=Invitation.STATUS_PENDING).exists():
            raise serializers.ValidationError(
                "A pending invitation already exists for this email under the same tenant."
            )

        # Check expiration_date is not in the past
        expiration_date = data.get('expiration_date')
        if expiration_date and expiration_date < timezone.now():
            raise serializers.ValidationError("Expiration date cannot be in the past.")

        # Cleaned email
        data['email'] = email
        # Strip name whitespace
        data['name'] = data['name'].strip()

        return data
