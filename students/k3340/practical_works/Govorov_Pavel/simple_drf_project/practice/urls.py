from rest_framework.routers import SimpleRouter
from warriors.views import ProfessionViewSet, SkillViewSet, WarriorViewSet

router = SimpleRouter()
router.register("professions", ProfessionViewSet)
router.register("skills", SkillViewSet)
router.register("warriors", WarriorViewSet)
urlpatterns = router.urls
