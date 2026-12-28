from rest_framework.routers import DefaultRouter

from .views import (
    CustomerViewSet,
    DepartmentViewSet,
    EmployeeViewSet,
    PositionViewSet,
    ProjectContractViewSet,
    ProjectViewSet,
    TaskAssignmentViewSet,
    TaskViewSet,
)

router = DefaultRouter()
router.register("customers", CustomerViewSet, basename="customer")
router.register("departments", DepartmentViewSet, basename="department")
router.register("positions", PositionViewSet, basename="position")
router.register("employees", EmployeeViewSet, basename="employee")
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")
router.register(
    "project-contracts",
    ProjectContractViewSet,
    basename="project-contract",
)
router.register(
    "task-assignments",
    TaskAssignmentViewSet,
    basename="task-assignment",
)

urlpatterns = router.urls
