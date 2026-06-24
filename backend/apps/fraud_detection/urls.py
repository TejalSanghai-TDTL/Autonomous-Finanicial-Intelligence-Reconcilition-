from rest_framework.routers import DefaultRouter
from .views import FraudAlertViewSet

router = DefaultRouter()
router.register(r'', FraudAlertViewSet)
urlpatterns = router.urls
