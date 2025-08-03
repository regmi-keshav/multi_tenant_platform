import stripe
import logging
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('service_circuit_breaker')

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeChargeView(APIView):

    def post(self, request, *args, **kwargs):
        try:
            charge = stripe.Charge.create(
                amount=1000,
                currency="usd",
                source="tok_visa",  # Test card token
                description="Test Charge via Stripe"
            )
            return Response({'status': 'success', 'charge_id': charge['id']}, status=status.HTTP_200_OK)

        except stripe.error.StripeError as e:
            logger.error(f"Stripe API Error: {str(e)}")

            # If the Stripe API call fails, we log the error and return a 500 response for testing purposes.
            # This simulates the behavior of the circuit breaker middleware.

            return Response(
                {"detail": f"Stripe API failure: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
