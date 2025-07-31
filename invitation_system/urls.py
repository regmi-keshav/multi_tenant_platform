from django.urls import path
from .views import TenantCreateAPIView, InvitationCreateView, AcceptInvitationView

urlpatterns = [
    path('tenants/register/', TenantCreateAPIView.as_view(), name='tenant-create'),
    path('invitations/', InvitationCreateView.as_view(), name='invitation-create'),
    path('invitations/accept/', AcceptInvitationView.as_view(), name='accept-invitation'),
]
