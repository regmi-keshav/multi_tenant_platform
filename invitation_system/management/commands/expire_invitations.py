from django.core.management.base import BaseCommand
from django.utils import timezone
from invitation_system.models import Invitation

class Command(BaseCommand):
    help = "Marks all expired pending invitations as EXPIRED."

    def handle(self, *args, **options):
        now = timezone.now()
        expired_invitations = Invitation.objects.filter(
            status=Invitation.STATUS_PENDING,
            expiration_date__lt=now
        )

        count = expired_invitations.update(status=Invitation.STATUS_EXPIRED)

        self.stdout.write(self.style.SUCCESS(
            f"Successfully marked {count} invitations as expired."
        ))
