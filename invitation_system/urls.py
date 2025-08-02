from django.urls import path
from .views import ( 
    InvitationCreateView, 
    AcceptInvitationView, 
    CancelInvitationView
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('', InvitationCreateView.as_view(), name='invitation-create'),
    path('accept/<uuid:token>/', AcceptInvitationView.as_view(), name='invitation-accept'),
    path('cancel/<int:invitation_id>/', CancelInvitationView.as_view(), name='cancel-invitation'),
]

 
