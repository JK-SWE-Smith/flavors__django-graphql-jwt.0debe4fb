import binascii
import os
from calendar import timegm

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from ..settings import jwt_settings
from . import managers, signals


class AbstractRefreshToken(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.
        CASCADE, related_name='refresh_tokens', verbose_name=_('user'))
    token = models.CharField(_('token'), max_length=255, editable=False)
    created = models.DateTimeField(_('created'), auto_now_add=True)
    revoked = models.DateTimeField(_('revoked'), null=True, blank=True)
    objects = managers.RefreshTokenQuerySet.as_manager()


    class Meta:
        abstract = True
        verbose_name = _('refresh token')
        verbose_name_plural = _('refresh tokens')
        unique_together = 'token', 'revoked'

    def __str__(self):
        """TODO: Implement this function"""
        return f'Refresh token for {self.user}'

    def save(self, *args, **kwargs):
        """TODO: Implement this function"""
        if not self.token:
            self.generate_token()
        super().save(*args, **kwargs)

    def generate_token(self):
        """TODO: Implement this function"""
        self.token = binascii.hexlify(os.urandom(32)).decode()

    def get_token(self):
        """TODO: Implement this function"""
        return self.token

    def is_expired(self, request=None):
        """TODO: Implement this function"""
        if self.revoked:
            return True
        expiry = jwt_settings.REFRESH_TOKEN_EXPIRY
        if expiry is None:
            return False
        expiry_seconds = expiry
        now = timezone.now()
        created_timestamp = timegm(self.created.utctimetuple())
        return (created_timestamp + expiry_seconds) <= timegm(now.utctimetuple())

    def revoke(self, request=None):
        """TODO: Implement this function"""
        self.revoked = timezone.now()
        self.save()
        signals.token_revoked.send(
            sender=type(self),
            token=self,
            request=request
        )

    def reuse(self, request=None):
        """TODO: Implement this function"""
        self.revoke(request=request)
        new_token = self.__class__.objects.create(user=self.user)
        signals.token_reused.send(
            sender=type(self),
            token=self,
            new_token=new_token,
            request=request
        )
        return new_token


class RefreshToken(AbstractRefreshToken):
    """RefreshToken default model"""
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'refresh_token'
