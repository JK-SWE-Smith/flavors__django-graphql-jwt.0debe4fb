from django.utils.functional import lazy
from django.utils.translation import gettext as _

from ..exceptions import JSONWebTokenError
from ..settings import jwt_settings
from .utils import get_refresh_token_model


def get_refresh_token(token, context=None):
    RefreshToken = get_refresh_token_model()

    try:
        return jwt_settings.JWT_GET_REFRESH_TOKEN_HANDLER(
            refresh_token_model=RefreshToken,
            token=token,
            context=context,
        )

    except RefreshToken.DoesNotExist:
        raise JSONWebTokenError(_("Invalid refresh token"))


def create_refresh_token(user, refresh_token=None):
    """TODO: Implement this function"""
    RefreshToken = get_refresh_token_model()
    
    if refresh_token:
        return RefreshToken.objects.create(user=user, token=refresh_token)
    
    return RefreshToken.objects.create(user=user)


refresh_token_lazy = lazy(
    lambda user, refresh_token=None: create_refresh_token(
        user,
        refresh_token,
    ).get_token(),
    str,
)
