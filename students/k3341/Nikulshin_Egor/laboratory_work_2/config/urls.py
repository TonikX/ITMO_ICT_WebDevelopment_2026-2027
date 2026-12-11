from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('racing.urls')),
    path('', include('project_first_app.urls')),
    path('accounts/', include('accounts.urls')),
]