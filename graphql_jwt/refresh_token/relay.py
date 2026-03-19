import graphene

from . import mixins


class Revoke(mixins.RevokeMixin, graphene.ClientIDMutation):
    class Input:
        refresh_token = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, *args, **kwargs):
        cls.revoke(*args, **kwargs)
        return True


class DeleteRefreshTokenCookie(
    mixins.DeleteRefreshTokenCookieMixin,
    graphene.ClientIDMutation,
):
    @classmethod
    def mutate_and_get_payload(cls, *args, **kwargs):
        """TODO: Implement this function"""
        return cls.delete_refresh_token_cookie(*args, **kwargs)
