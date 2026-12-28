from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="owner_detail", permanent=False), {"owner_id": 1}),
    path("owner/<int:owner_id>/", views.owner_detail, name="owner_detail"),
]
