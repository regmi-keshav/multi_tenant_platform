from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import AbstractUser
import uuid

def default_expiration_date():
    """This function will be called each time a new Invitation instance is created,
    so each record gets its own expiration date set 7 days from creation time."""

    return timezone.now() + timedelta(days=7)



class Tenant(models.Model):
    """
    Tenant represents an organization or client in the multi-tenant platform.
    One Tenant can have multiple Invitations for users to join.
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
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'tenant')  # Ensure a user can't join the same tenant twice

    def __str__(self):
        return f"{self.user.email} - {self.tenant.name}"

class Invitation(models.Model):
    """
    Invitation model to invite users to join a Tenant on the platform.
    The expiration_date defaults to 7 days after creation.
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
    
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    expiration_date = models.DateTimeField(default=default_expiration_date)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_expired(self):
        """Returns True if the invitation has expired."""
        return timezone.now() > self.expiration_date

    def mark_expired(self):
        """
        Mark invitation as expired if pending and expiration_date passed.
        Use this in management commands or Celery tasks.
        """
        if self.status == self.STATUS_PENDING and self.is_expired():
            self.status = self.STATUS_EXPIRED
            self.save(update_fields=['status'])

    def __str__(self):
        return f"Invitation({self.email}, Tenant={self.tenant.name}, Status={self.status})"
