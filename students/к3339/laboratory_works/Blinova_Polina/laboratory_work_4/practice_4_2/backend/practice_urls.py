from django.urls import path

from warriors_app.views import WarriorCreateAPIView, WarriorListAPIView

urlpatterns = [
    path("warriors/list/", WarriorListAPIView.as_view()),
    path("warrior/create1", WarriorCreateAPIView.as_view()),
]
