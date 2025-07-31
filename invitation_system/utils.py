from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse

def send_invitation_email(invitation):
    subject = "You're invited to join our platform"
    accept_path = reverse('invitation-accept', kwargs={'token': invitation.token})
    accept_url = f"{settings.SITE_URL}{accept_path}"

    message = (
        f"Hi {invitation.name},\n\n"
        f"You have been invited to join {invitation.tenant.name}.\n\n"
        f"Your assigned role will be: {invitation.role.capitalize()}.\n\n"
        f"Please click the link below to accept your invitation and set your password:\n"
        f"{accept_url}\n\n"
        f"This link expires on {invitation.expiration_date.strftime('%Y-%m-%d %H:%M:%S')}.\n\n"
        "If you did not expect this invitation, please ignore this email.\n\n"
        "Best regards,\nYour Team"
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [invitation.email],
        fail_silently=False,
    )
