from django.contrib.auth import authenticate
from django.contrib.auth.middleware import get_user
from django.contrib.auth.models import AnonymousUser

from ._compat import get_root_type
from .path import PathDict
from .settings import jwt_settings
from .utils import get_http_authorization, get_token_argument

__all__ = [
    "allow_any",
    "JSONWebTokenMiddleware",
]


def allow_any(info, **kwargs):
    root_type = get_root_type(info)
    field = root_type.fields.get(info.field_name)

    if field is None:
        return False

    graphene_type = getattr(field.type, "graphene_type", None)

    return graphene_type is not None and issubclass(
        graphene_type, tuple(jwt_settings.JWT_ALLOW_ANY_CLASSES)
    )


def _authenticate(request):
    is_anonymous = not hasattr(request, "user") or request.user.is_anonymous
    return is_anonymous and get_http_authorization(request) is not None


class JSONWebTokenMiddleware:

    def __init__(self):
        pass

    def authenticate_context(self, info, **kwargs):
        """Authenticate the request and return the user."""
        request = info.context
        return authenticate(request)

    def resolve(self, next, root, info, **kwargs):
        """Resolve the field, authenticating if necessary."""
        request = info.context

        # Check if user is already authenticated
        if hasattr(request, 'user') and request.user.is_authenticated:
            return next(root, info, **kwargs)

        # Check if this field allows any (unauthenticated access)
        if allow_any(info, **kwargs):
            return next(root, info, **kwargs)

        # Try to authenticate using JWT
        user = self.authenticate_context(info, **kwargs)
        if user and isinstance(user, AnonymousUser):
            user = None

        if user:
            request.user = user

        return next(root, info, **kwargs)
