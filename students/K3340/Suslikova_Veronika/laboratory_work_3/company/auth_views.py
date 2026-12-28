from djoser.views import TokenDestroyView
from drf_spectacular.utils import extend_schema, extend_schema_view


@extend_schema_view(
    post=extend_schema(
        request=None,
        responses={204: None},
        summary="Logout and invalidate the current token",
    )
)
class TokenLogoutView(TokenDestroyView):
    pass
