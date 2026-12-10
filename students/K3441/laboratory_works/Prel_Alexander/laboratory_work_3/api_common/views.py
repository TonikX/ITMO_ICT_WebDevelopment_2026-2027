from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone


class ApiIndex(APIView):
    """ЛР3, Прель Александр, К3441. Ссылки на API. Для изменения данных войдите как admin."""

    permission_classes = [AllowAny]

    def get(self, request):
        paths = {
            "registration": "/api/auth/users/",
            "login_token": "/api/auth/token/login/",
            "logout_token": "/api/auth/token/logout/",
            "current_user": "/api/auth/users/me/",
            "warriors": "/api/practice/warriors/",
            "skills": "/api/practice/skills/",
            "professions": "/api/practice/professions/",
            "hotel": "/api/hotel/",
            "free_rooms": "/api/hotel/analytics/free-rooms/",
            "quarterly_report": "/api/hotel/analytics/quarterly/?quarter={}".format(
                (timezone.localdate().month - 1) // 3 + 1
            ),
        }
        return Response({name: request.build_absolute_uri(path) for name, path in paths.items()})
