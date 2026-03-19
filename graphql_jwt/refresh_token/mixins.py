from calendar import timegm

from django.utils.translation import gettext as _

import graphene
from graphene.utils.thenables import maybe_thenable

from .. import exceptions
from ..decorators import csrf_rotation, refresh_expiration, setup_jwt_cookie
from ..settings import jwt_settings
from . import signals
from .decorators import ensure_refresh_token
from .shortcuts import create_refresh_token, get_refresh_token, refresh_token_lazy


class RefreshTokenMixin:
    class Fields:
        refresh_token = graphene.String()

    @classmethod
    @setup_jwt_cookie
    @csrf_rotation
    @refresh_expiration
    @ensure_refresh_token
    def refresh(cls, root, info, refresh_token, **kwargs):
        """TODO: Implement this function"""
        context = info.context
        refresh_token_obj = get_refresh_token(refresh_token, context)
        new_refresh_token = create_refresh_token(refresh_token_obj.user, context)
    
        signals.refresh_token_sent.send(
            sender=cls,
            request=context,
            refresh_token=refresh_token_obj,
            new_refresh_token=new_refresh_token,
        )
    
        return cls(refresh_token=new_refresh_token.token)


class RevokeMixin:
    revoked = graphene.Int(required=True)

    @classmethod
    @ensure_refresh_token
    def revoke(cls, root, info, refresh_token, **kwargs):
        context = info.context
        refresh_token_obj = get_refresh_token(refresh_token, context)
        refresh_token_obj.revoke(context)
        return cls(revoked=timegm(refresh_token_obj.revoked.timetuple()))


class DeleteRefreshTokenCookieMixin:
    deleted = graphene.Boolean(required=True)

    @classmethod
    def delete_cookie(cls, root, info, **kwargs):
        context = info.context
        context.delete_refresh_token_cookie = (
            jwt_settings.JWT_REFRESH_TOKEN_COOKIE_NAME in context.COOKIES
            and getattr(context, "jwt_cookie", False)
        )
        return cls(deleted=context.delete_refresh_token_cookie)
