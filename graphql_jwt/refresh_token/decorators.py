from functools import wraps

from django.utils.translation import gettext as _

from .. import exceptions
from ..settings import jwt_settings


def ensure_refresh_token(f):
    """TODO: Implement this function"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        # Try to get refresh token from kwargs
        refresh_token = kwargs.get('refresh_token')
        
        # If not in kwargs, try to get from request object (first positional arg)
        if not refresh_token:
            for arg in args:
                if hasattr(arg, 'data'):
                    refresh_token = arg.data.get('refresh_token')
                    break
                elif hasattr(arg, 'POST'):
                    refresh_token = arg.POST.get('refresh_token')
                    break
        
        if not refresh_token:
            raise exceptions.RefreshTokenRequired()
        
        # Validate the refresh token using jwt_settings
        try:
            jwt_settings.REFRESH_TOKEN_VALIDATOR(refresh_token)
        except Exception:
            raise exceptions.InvalidRefreshToken()
        
        return f(*args, **kwargs)
    
    return wrapper
