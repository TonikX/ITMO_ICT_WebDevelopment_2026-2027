from django.urls import include, path
from django.views.generic import RedirectView
from djoser.serializers import TokenSerializer
from djoser.views import TokenCreateView, TokenDestroyView, UserViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


@extend_schema_view(post=extend_schema(responses={200: TokenSerializer}))
class LoginView(TokenCreateView):
    pass


@extend_schema_view(post=extend_schema(request=None, responses={204: None}))
class LogoutView(TokenDestroyView):
    pass


@extend_schema_view(set_password=extend_schema(responses={204: None}))
class AccountViewSet(UserViewSet):
    pass


urlpatterns = [
    path("", RedirectView.as_view(url="/api/docs/")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("api/auth/users/", AccountViewSet.as_view({"post": "create"})),
    path("api/auth/users/me/", AccountViewSet.as_view({"get": "me", "patch": "me"})),
    path("api/auth/users/set_password/", AccountViewSet.as_view({"post": "set_password"})),
    path("api/auth/token/login/", LoginView.as_view()),
    path("api/auth/token/logout/", LogoutView.as_view()),
    path("api/", include("library.urls")),
]
