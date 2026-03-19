from django.apps import apps

from ..settings import jwt_settings


def get_refresh_token_model():
    """TODO: Implement this function"""
    return apps.get_model(jwt_settings.REFRESH_TOKEN_MODEL)


def get_refresh_token_by_model(refresh_token_model, token, context=None):
    """TODO: Implement this function"""
    try:
        return refresh_token_model.objects.get(token=token)
    except refresh_token_model.DoesNotExist:
        return None
