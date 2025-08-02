from rest_framework import serializers
from django.contrib.auth import get_user_model
from invitation_system.models import Tenant, UserTenant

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


