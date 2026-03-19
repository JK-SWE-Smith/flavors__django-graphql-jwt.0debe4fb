from functools import wraps

from django.utils.translation import gettext as _

from .. import exceptions
from ..settings import jwt_settings


def ensure_refresh_token(f):
    @wraps(f)
    def wrapper(cls, root, info, refresh_token=None, *args, **kwargs):
        if refresh_token is None:
            if refresh_token is None:
                raise exceptions.JSONWebTokenError(
                    _("Refresh token is required"),
                )
        return f(cls, info, root, refresh_token, *args, **kwargs)

    return wrapper
