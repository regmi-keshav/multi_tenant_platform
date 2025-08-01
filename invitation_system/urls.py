from django.urls import path
from .views import (
    TenantCreateAPIView, 
    InvitationCreateView, 
    AcceptInvitationView, 
    CancelInvitationView,
    RegisterView
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),


    path('tenants/register/', TenantCreateAPIView.as_view(), name='tenant-create'),
    path('invitations/', InvitationCreateView.as_view(), name='invitation-create'),
    path('invitations/accept/<uuid:token>/', AcceptInvitationView.as_view(), name='invitation-accept'),
    path('invitations/cancel/<int:invitation_id>/', CancelInvitationView.as_view(), name='cancel-invitation'),
]

 
