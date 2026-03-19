from .refresh_token.shortcuts import create_refresh_token, get_refresh_token
from .settings import jwt_settings
from .utils import get_payload, get_user_by_payload

__all__ = [
    "get_token",
    "get_user_by_token",
    "get_refresh_token",
    "create_refresh_token",
]


def get_token(user, context=None, **extra):
    """TODO: Implement this function"""
    return jwt_settings.create_token(user, context)


def get_user_by_token(token, context=None):
    payload = get_payload(token, context)
    return get_user_by_payload(payload)
