from rest_framework import serializers
from django.utils import timezone
from django.contrib.auth.password_validation import validate_password
from .models import Tenant, Invitation, UserTenant, CustomUser, ROLE_CHOICES
from django.contrib.auth import get_user_model

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer to handle user registration."""
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class TenantCreateSerializer(serializers.ModelSerializer):
    """Serializer to create a tenant and link the creator as admin."""
    class Meta:
        model = Tenant
        fields = ['id', 'name']

    def create(self, validated_data):
        tenant = Tenant.objects.create(**validated_data)

        # The creator (request.user) is set as admin
        user = self.context['request'].user
        UserTenant.objects.create(user=user, tenant=tenant, role='admin')

        return tenant



class InvitationCreateSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(choices=ROLE_CHOICES, default='viewer')

    class Meta:
        model = Invitation
        fields = ['id', 'name', 'email', 'tenant', 'status', 'expiration_date', 'token', 'role']
        extra_kwargs = {
            'expiration_date': {'required': False},
            'status': {'read_only': True},
            'token': {'read_only': True},
            'id': {'read_only': True},
        }

    def validate(self, data):
        user = self.context['request'].user
        email = data['email'].lower().strip()
        tenant = data['tenant']

        # # Check if user is admin of this tenant
        # if not user.usertenant_set.filter(tenant=tenant, role='admin').exists():
        #     raise serializers.ValidationError("Only tenant admins can create invitations.")

        # Prevent duplicate active invites for same email + tenant + pending status
        if Invitation.objects.filter(email=email, tenant=tenant, status=Invitation.STATUS_PENDING).exists():
            raise serializers.ValidationError(
                "A pending invitation already exists for this email under the same tenant."
            )

        expiration_date = data.get('expiration_date')
        if expiration_date and expiration_date < timezone.now():
            raise serializers.ValidationError("Expiration date cannot be in the past.")

        role = data.get('role', 'viewer')
        if role not in dict(ROLE_CHOICES):
            raise serializers.ValidationError("Invalid role.")

        data['email'] = email
        data['name'] = data['name'].strip()

        return data

class AcceptInvitationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate(self, attrs):
        token = self.context.get("token")
        if not token:
            raise serializers.ValidationError("Token is required.")

        # Fetch invitation by token
        try:
            invitation = Invitation.objects.get(token=token)
        except Invitation.DoesNotExist:
            raise serializers.ValidationError("Invalid or expired token.")

        # Validate invitation status and expiry
        if invitation.status != Invitation.STATUS_PENDING:
            raise serializers.ValidationError(f"Invitation already {invitation.status.lower()}.")
        if invitation.expiration_date < timezone.now():
            raise serializers.ValidationError("This invitation has expired.")

        attrs["invitation"] = invitation
        return attrs

    def create(self, validated_data):
        invitation = validated_data["invitation"]
        username = validated_data["username"]
        password = validated_data["password"]
        email = invitation.email

        #  Ensure unique username
        if CustomUser.objects.filter(username=username).exists():
            raise serializers.ValidationError({"username": "This username is already taken."})

        # Create user using email from invitation
        user = CustomUser.objects.create_user(username=username, email=email, password=password)

        # Link user to tenant with the role from invitation
        UserTenant.objects.get_or_create(user=user, tenant=invitation.tenant, defaults={'role': invitation.role})

        # Mark invitation as accepted
        invitation.status = Invitation.STATUS_ACCEPTED
        invitation.save(update_fields=["status"])

        return user

class CancelInvitationSerializer(serializers.Serializer):
    tenant = serializers.IntegerField()

    def validate(self, attrs):
        user = self.context['request'].user
        invitation_id = self.context.get("invitation_id")
        tenant = attrs.get("tenant")

        try:
            invitation = Invitation.objects.get(id=invitation_id)
        except Invitation.DoesNotExist:
            raise serializers.ValidationError("Invitation not found.")

        if invitation.status != Invitation.STATUS_PENDING:
            raise serializers.ValidationError("Only pending invitations can be cancelled.")

        if invitation.tenant.id != tenant:
            raise serializers.ValidationError("Invitation does not belong to this tenant.")

        # Check user is admin of tenant
        if not user.usertenant_set.filter(tenant=tenant, role='admin').exists():
            raise serializers.ValidationError("Only tenant admins can cancel invitations.")

        if not Tenant.objects.filter(id=tenant).exists():
            raise serializers.ValidationError("Invalid tenant ID.")

        attrs["invitation"] = invitation
        return attrs

    def save(self, **kwargs):
        invitation = self.validated_data["invitation"]
        invitation.status = Invitation.STATUS_CANCELLED
        invitation.save(update_fields=["status"])
        return invitation
