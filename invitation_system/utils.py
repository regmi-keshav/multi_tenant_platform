from django.core.mail import send_mail
from django.conf import settings

def send_invitation_email(invitation):
    subject = "You're invited to join our platform"
    accept_url = f"http://127.0.0.1:8000/invitations/accept/{invitation.token}/"
    message = f"Hi {invitation.name},\n\nYou have been invited to join {invitation.tenant.name}.\nPlease click the link to accept your invitation and set your password:\n{accept_url}\n\nThis link expires on {invitation.expiration_date}."

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [invitation.email],
        fail_silently=False,
    )
