from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import timedelta
import uuid

# ---- Role Choices ----
ROLE_ADMIN = 'admin'
ROLE_EDITOR = 'editor'
ROLE_VIEWER = 'viewer'

ROLE_CHOICES = [
    (ROLE_ADMIN, 'Admin'),
    (ROLE_EDITOR, 'Editor'),
    (ROLE_VIEWER, 'Viewer'),
]

# ---- User ----
class CustomUser(AbstractUser):
    """
    Custom user model.
    - Keeps username (uses Django default authentication)
    - Enforces unique email for invitation and identification
    """
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.username


# ---- Tenant ----
class Tenant(models.Model):
    """
    Represents an organization (tenant).
    The creator becomes the admin (linked in UserTenant).
    """
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# ---- UserTenant ----
class UserTenant(models.Model):
    """
    Links users to tenants with specific roles.
    - Users can have multiple roles in different tenants.
    - Tenants are isolated by design.
    """
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'tenant')

    def __str__(self):
        return f"{self.user.username} - {self.tenant.name} ({self.role})"


# ---- Invitation ----
def default_expiration_date():
    return timezone.now() + timedelta(days=7)

class Invitation(models.Model):
    """
    Invitation to join a tenant.
    - Assigns role on acceptance.
    - Creates or links user when accepted.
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
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="invitations")
    email = models.EmailField()
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    expiration_date = models.DateTimeField(default=default_expiration_date)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.expiration_date

    def mark_expired(self):
        if self.status == self.STATUS_PENDING and self.is_expired():
            self.status = self.STATUS_EXPIRED
            self.save(update_fields=['status'])

    def __str__(self):
        return f"Invitation({self.email}, Tenant={self.tenant.name}, Status={self.status})"
