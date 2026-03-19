from django.core.management.base import BaseCommand
from django.db.models import Q
from django.template.defaultfilters import pluralize

from ...utils import get_refresh_token_model


from django.core.management.base import BaseCommand
from django.db.models import Q
from django.template.defaultfilters import pluralize
from django.utils import timezone

from ...utils import get_refresh_token_model


class Command(BaseCommand):
    help = 'Clears refresh tokens'

    def add_arguments(self, parser):
        parser.add_argument(
            '--expired',
            action='store_true',
            dest='expired',
            default=False,
            help='Clear only expired tokens',
        )

    def handle(self, expired, *args, **options):
        RefreshToken = get_refresh_token_model()
        
        if expired:
            tokens = RefreshToken.objects.filter(expires_at__lt=timezone.now())
            count = tokens.count()
            tokens.delete()
            self.stdout.write(f'Cleared {count} expired refresh token{pluralize(count)}.')
        else:
            count = RefreshToken.objects.all().count()
            RefreshToken.objects.all().delete()
            self.stdout.write(f'Cleared {count} refresh token{pluralize(count)}.')
