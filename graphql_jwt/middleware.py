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
        self.cached_allow_any = set()

        if jwt_settings.JWT_ALLOW_ARGUMENT:
            self.cached_authentication = PathDict()

    def authenticate_context(self, info, **kwargs):
        root_path = info.path[0]

        if root_path not in self.cached_allow_any:
            if jwt_settings.JWT_ALLOW_ANY_HANDLER(info, **kwargs):
                self.cached_allow_any.add(root_path)
                return True
            else:
                self.cached_allow_any.add(root_path)
                return False
        return False

    def resolve(self, next, root, info, **kwargs):
        if self.authenticate_context(info, **kwargs):
            request = info.context

            if _authenticate(request):
                user = authenticate(request)
            elif jwt_settings.JWT_ALLOW_ARGUMENT:
                token = get_token_argument(info, **kwargs)
                if token:
                    user = authenticate(request, token=token)
                else:
                    user = None
            else:
                user = None

            if user is not None:
                request.user = user

        return next(root, info, **kwargs)
