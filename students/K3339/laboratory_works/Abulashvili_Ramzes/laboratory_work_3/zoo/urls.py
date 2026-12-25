from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import serializers
from . import views


class ZooRouter(DefaultRouter):
    def get_api_root_view(self, api_urls=None):
        view = super().get_api_root_view(api_urls)
        view.initkwargs["api_root_dict"].update({
            "reports": "report-index",
            "auth-register": "zoo-register",
            "auth-token": "zoo-token",
            "auth-account": "zoo-account",
        })
        return view


router = ZooRouter()
for route, serializer in [
    ("habitats", serializers.HabitatSerializer),
    ("buildings", serializers.BuildingSerializer),
    ("enclosures", serializers.EnclosureSerializer),
    ("placements", serializers.PlacementSerializer),
    ("diet-types", serializers.DietTypeSerializer),
    ("diets", serializers.DietSerializer),
    ("diet-assignments", serializers.DietAssignmentSerializer),
    ("wintering-sites", serializers.WinteringSiteSerializer),
    ("bird-migrations", serializers.BirdMigrationSerializer),
    ("reptile-profiles", serializers.ReptileProfileSerializer),
    ("animal-employees", serializers.AnimalEmployeeSerializer),
    ("zoos", serializers.ZooSerializer),
    ("leases", serializers.LeaseSerializer),
    ("purchases", serializers.PurchaseSerializer),
]:
    router.register(route, views.ZooRecordViewSet.for_serializer(serializer), basename=route)

router.register("departments", views.DepartmentViewSet, basename="departments")
router.register("animals", views.AnimalViewSet, basename="animals")
router.register("employees", views.EmployeeViewSet, basename="employees")

urlpatterns = [
    path("reports/", views.report_index, name="report-index"),
    path("reports/department-counts/", views.department_counts, name="department-counts"),
    path("reports/shared-animals/", views.shared_animals, name="shared-animals"),
    path("reports/animals/<int:pk>/building-neighbors/", views.building_neighbors, name="building-neighbors"),
    path("reports/empty-enclosures/", views.empty_enclosures, name="empty-enclosures"),
    path("reports/incoming-leases/", views.incoming_leases, name="incoming-leases"),
    path("reports/outgoing-leases/", views.outgoing_leases, name="outgoing-leases"),
    path("", include(router.urls)),
]
