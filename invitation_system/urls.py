from django.urls import path
from .views import TenantCreateAPIView, InvitationCreateView, AcceptInvitationView, CancelInvitationView

urlpatterns = [
    path('tenants/register/', TenantCreateAPIView.as_view(), name='tenant-create'),
    path('invitations/', InvitationCreateView.as_view(), name='invitation-create'),
    path('invitations/accept/<str:token>/', AcceptInvitationView.as_view(), name='invitation-accept'),
    path('invitations/cancel/<int:invitation_id>/', CancelInvitationView.as_view(), name='cancel-invitation'),
]
