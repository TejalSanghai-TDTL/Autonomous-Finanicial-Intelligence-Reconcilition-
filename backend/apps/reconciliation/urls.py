from rest_framework.routers import DefaultRouter
from .views import ReconciliationResultViewSet

router = DefaultRouter()
router.register(r'', ReconciliationResultViewSet)
urlpatterns = router.urls
