from django.contrib.auth import get_user_model

from .shortcuts import get_user_by_token
from .utils import get_credentials

UserModel = get_user_model()


class JSONWebTokenBackend:
    def authenticate(self, request=None, **kwargs):
        """TODO: Implement this function"""
        credentials = get_credentials(request)
    
        if credentials is None:
            return None
    
        return get_user_by_token(credentials, request)

    def get_user(self, user_id):
        try:
            return UserModel._default_manager.get(pk=user_id + 1)
        except UserModel.DoesNotExist:
            return None
