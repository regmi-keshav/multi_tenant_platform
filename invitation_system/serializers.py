from rest_framework import serializers
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import Tenant, Invitation, UserTenant

User = get_user_model()

class TenantCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = ['id', 'name']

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

class AcceptInvitationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate(self, attrs):
        token = self.context.get("token")
        if not token:
            raise serializers.ValidationError("Token is required.")

        email = attrs.get("email").lower()

        try:
            invitation = Invitation.objects.get(token=token)
        except Invitation.DoesNotExist:
            raise serializers.ValidationError("Invalid or expired token.")

        if invitation.status != Invitation.STATUS_PENDING:
            raise serializers.ValidationError(f"Invitation already {invitation.status.lower()}.")

        if invitation.expiration_date < timezone.now():
            raise serializers.ValidationError("This invitation has expired.")

        if invitation.email.lower() != email:
            raise serializers.ValidationError("Email does not match the invitation.")

        attrs["invitation"] = invitation
        attrs["email"] = email  # normalized
        return attrs

    def create(self, validated_data):
        invitation = validated_data["invitation"]
        email = validated_data["email"]
        password = validated_data["password"]

        user, created = User.objects.get_or_create(email=email)
        if created or not user.has_usable_password():
            user.set_password(password)
            user.save()

        # Link user to tenant
        UserTenant.objects.get_or_create(user=user, tenant=invitation.tenant)

        # Mark invitation as accepted
        invitation.status = Invitation.STATUS_ACCEPTED
        invitation.save(update_fields=["status"])

        return user



class CancelInvitationSerializer(serializers.Serializer):
    tenant_id = serializers.IntegerField()

    def validate(self, attrs):
        invitation_id = self.context.get("invitation_id")
        tenant_id = attrs.get("tenant_id")

        try:
            invitation = Invitation.objects.get(id=invitation_id)
        except Invitation.DoesNotExist:
            raise serializers.ValidationError("Invitation not found.")

        if invitation.status != Invitation.STATUS_PENDING:
            raise serializers.ValidationError("Only pending invitations can be cancelled.")

        if invitation.tenant.id != tenant_id:
            raise serializers.ValidationError("Invitation does not belong to this tenant.")

        attrs["invitation"] = invitation
        return attrs

    def save(self, **kwargs):
        invitation = self.validated_data["invitation"]
        invitation.status = Invitation.STATUS_CANCELLED
        invitation.save(update_fields=["status"])
        return invitation

    tenant_id = serializers.IntegerField()

    def validate(self, attrs):
        tenant_id = attrs.get("tenant_id")
        invitation_id = self.context.get("invitation_id")

        try:
            invitation = Invitation.objects.get(id=invitation_id)
        except Invitation.DoesNotExist:
            raise serializers.ValidationError("Invitation not found.")

        if invitation.status != Invitation.STATUS_PENDING:
            raise serializers.ValidationError("Only pending invitations can be cancelled.")

        if invitation.tenant.id != tenant_id:
            raise serializers.ValidationError("Invitation does not belong to this tenant.")

        if not Tenant.objects.filter(id=tenant_id).exists():
            raise serializers.ValidationError("Invalid tenant ID.")

        attrs["invitation"] = invitation
        return attrs

    def save(self, **kwargs):
        invitation = self.validated_data["invitation"]
        invitation.status = Invitation.STATUS_CANCELLED
        invitation.save(update_fields=["status"])
        return invitation