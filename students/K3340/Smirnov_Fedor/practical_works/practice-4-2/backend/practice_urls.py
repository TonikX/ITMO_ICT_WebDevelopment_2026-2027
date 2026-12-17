from django.urls import path
from warriors_app.models import Warrior
from warriors_app.views import WarriorCreateAPIView, WarriorListAPIView

urlpatterns = [
    # После создания новый воин будет на первой странице списка.
    path("warriors/list/", WarriorListAPIView.as_view(queryset=Warrior.objects.order_by("-pk"))),
    path("warrior/create1", WarriorCreateAPIView.as_view()),
]
