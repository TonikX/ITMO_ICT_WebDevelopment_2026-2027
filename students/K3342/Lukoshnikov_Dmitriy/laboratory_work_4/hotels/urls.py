from django.contrib import admin
from django.conf import settings
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from django.views.static import serve
from rest_framework.pagination import LimitOffsetPagination
from warriors_app.views import WarriorListAPIView, WarriorCreateAPIView

class PracticePagination(LimitOffsetPagination):
    default_limit = 20

class PracticeWarriors(WarriorListAPIView):
    queryset = WarriorListAPIView.queryset.order_by('-id')
    pagination_class = PracticePagination

urlpatterns = [
    path('admin/', admin.site.urls),
    path('warriors/list/', PracticeWarriors.as_view()),
    path('warrior/create1', WarriorCreateAPIView.as_view()),
    path('api/exchange/', include('exchange_app.urls')),
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.authtoken')),
    re_path(r'^(?P<path>assets/.+|mark\.svg|notices\.txt)$', serve, {'document_root': settings.CLIENT_DIR}),
    re_path(r'^(?!api/|auth/|admin/|static/)[^./]*/?$', TemplateView.as_view(template_name='index.html'))
]
