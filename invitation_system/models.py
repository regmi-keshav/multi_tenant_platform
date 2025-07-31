from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import AbstractUser
import uuid

# Role choices defined once, reusable
ROLE_ADMIN = 'admin'
ROLE_EDITOR = 'editor'
ROLE_VIEWER = 'viewer'

ROLE_CHOICES = [
    (ROLE_ADMIN, 'Admin'),
    (ROLE_EDITOR, 'Editor'),
    (ROLE_VIEWER, 'Viewer'),
]

def default_expiration_date():
    """Each invitation expires 7 days after creation."""
    return timezone.now() + timedelta(days=7)


class Tenant(models.Model):
    """
    Tenant represents an organization or client in the multi-tenant platform.
    """
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    

class CustomUser(AbstractUser):
    tenants = models.ManyToManyField('Tenant', through='UserTenant')
    email = models.EmailField(unique=True)
    username = None
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []


class UserTenant(models.Model):
    """
    Intermediate model to link users with tenants and assign roles.
    Role here defines user's permission level in the tenant.
    """
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'tenant')  # User can join a tenant only once

    def __str__(self):
        return f"{self.user.email} - {self.tenant.name} ({self.role})"


class Invitation(models.Model):
    """
    Invitation to invite users to join a Tenant.
    Contains the role they will get on acceptance.
    """
    STATUS_PENDING = "PENDING"
    STATUS_ACCEPTED = "ACCEPTED"
    STATUS_CANCELLED = "CANCELLED"
    STATUS_EXPIRED = "EXPIRED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_ACCEPTED, "Accepted"),
        (STATUS_CANCELLED, "Cancelled"),
        (STATUS_EXPIRED, "Expired"),
    ]

    name = models.CharField(max_length=255)
    email = models.EmailField()
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="invitations")
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)  # Role assigned on invitation
    
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    expiration_date = models.DateTimeField(default=default_expiration_date)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_expired(self):
        """Returns True if invitation has expired."""
        return timezone.now() > self.expiration_date

    def mark_expired(self):
        """Mark invitation expired if past expiration and still pending."""
        if self.status == self.STATUS_PENDING and self.is_expired():
            self.status = self.STATUS_EXPIRED
            self.save(update_fields=['status'])

    def __str__(self):
        return f"Invitation({self.email}, Tenant={self.tenant.name}, Role={self.role}, Status={self.status})"
