from django.urls import include, path
from djoser.views import TokenCreateView, TokenDestroyView, UserViewSet
from rest_framework.routers import SimpleRouter
from zoo import serializers, views

router = SimpleRouter()
router.register("animals", views.AnimalViewSet)
router.register("departments", views.DepartmentViewSet)
for prefix, serializer in (
    ("buildings", serializers.BuildingSerializer),
    ("cages", serializers.CageSerializer),
    ("habitats", serializers.HabitatSerializer),
    ("sellers", serializers.SellerSerializer),
    ("winter-places", serializers.WinterPlaceSerializer),
    ("diet-types", serializers.DietTypeSerializer),
    ("diets", serializers.DietSerializer),
    ("staff", serializers.StaffSerializer),
    ("zoos", serializers.ZooSerializer),
):
    views.register_catalog(router, prefix, serializer)

urlpatterns = [
    path("api-auth/", include("rest_framework.urls")),
    path("auth/users/", UserViewSet.as_view({"post": "create"}), name="user-list"),
    path("auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"}), name="user-me"),
    path("auth/users/set_password/", UserViewSet.as_view({"post": "set_password"}), name="user-set-password"),
    path("auth/token/login/", TokenCreateView.as_view(), name="login"),
    path("auth/token/logout/", TokenDestroyView.as_view(), name="logout"),
    path("api/departments/counts/", views.department_counts),
    path("api/animals/shared-cages/", views.shared_cage_animals),
    path("api/animals/<int:pk>/building-neighbors/", views.building_neighbors),
    path("api/cages/empty/", views.empty_cages),
    path("api/rentals/incoming-summary/", views.incoming_rentals),
    path("api/rentals/outgoing-report/", views.outgoing_rentals),
    path("api/", include(router.urls)),
]
