from django.utils.translation import gettext as _

import graphene
from graphene.types.generic import GenericScalar
from graphene.utils.thenables import maybe_thenable

from . import exceptions, signals
from .decorators import csrf_rotation, ensure_token, setup_jwt_cookie
from .refresh_token.mixins import RefreshTokenMixin
from .settings import jwt_settings
from .utils import get_payload, get_user_by_payload


class JSONWebTokenMixin:
    payload = GenericScalar(required=True)
    refresh_expires_in = graphene.Int(required=True)

    @classmethod
    def Field(cls, *args, **kwargs):
        if not jwt_settings.JWT_HIDE_TOKEN_FIELDS:
            cls._meta.fields["token"] = graphene.Field(graphene.String, required=True)

            if jwt_settings.JWT_LONG_RUNNING_REFRESH_TOKEN:
                cls._meta.fields["refresh_token"] = graphene.Field(
                    graphene.String,
                    required=True,
                )

        return super().Field(*args, **kwargs)


class ObtainJSONWebTokenMixin(JSONWebTokenMixin):
    @classmethod
    def __init_subclass_with_meta__(cls, name=None, **options):
        assert getattr(cls, "resolve", None), (
            f"{name or cls.__name__}.resolve "
            "method is required in a JSONWebTokenMutation."
        )

        super().__init_subclass_with_meta__(name=name, **options)


class VerifyMixin:
    payload = GenericScalar(required=True)

    @classmethod
    @ensure_token
    def verify(cls, root, info, token, **kwargs):
        return cls(payload=get_payload(token, info.context))


class ResolveMixin:
    @classmethod
    def resolve(cls, root, info, **kwargs):
        return cls()


class KeepAliveRefreshMixin:


    class Fields:
        token = graphene.String()

    @classmethod
    @setup_jwt_cookie
    @csrf_rotation
    @ensure_token
    def refresh(cls, root, info, token, **kwargs):
        payload = get_payload(token, info.context)
        user = get_user_by_payload(payload)

        # Generate new token payload
        new_payload = jwt_settings.JWT_PAYLOAD_HANDLER(user, info.context)
        # Update with original payload data (e.g., token_id for revocation)
        new_payload.update(payload)

        # Generate new token
        token = jwt_settings.JWT_ENCODE_HANDLER(new_payload, info.context)

        return cls(token=token)


class RefreshMixin(
    (
        RefreshTokenMixin
        if jwt_settings.JWT_LONG_RUNNING_REFRESH_TOKEN
        else KeepAliveRefreshMixin
    ),
    JSONWebTokenMixin,
):
    """RefreshMixin"""


class DeleteJSONWebTokenCookieMixin:
    deleted = graphene.Boolean(required=True)

    @classmethod
    def delete_cookie(cls, root, info, **kwargs):
        context = info.context
        context.delete_jwt_cookie = (
            jwt_settings.JWT_COOKIE_NAME in context.COOKIES
            and getattr(context, "jwt_cookie", False)
        )
        return cls(deleted=context.delete_jwt_cookie)
