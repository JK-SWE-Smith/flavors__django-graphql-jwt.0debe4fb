from django.db import models
from django.db.models import Case
from django.db.models import Value as V
from django.db.models import When
from django.utils import timezone

from ..settings import jwt_settings


class RefreshTokenQuerySet(models.QuerySet):

    def expired(self):
        """Filter expired refresh tokens."""
        return self.filter(expires_at__lt=timezone.now())
