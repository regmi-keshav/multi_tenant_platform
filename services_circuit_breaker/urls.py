from django.urls import path
from .views import StripeChargeView

urlpatterns = [
    path('charge/', StripeChargeView.as_view(), name='real-stripe-charge'),
]
