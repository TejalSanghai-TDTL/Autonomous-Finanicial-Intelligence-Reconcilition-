from rest_framework.routers import DefaultRouter
from .views import ExceptionRecordViewSet

router = DefaultRouter()
router.register(r'', ExceptionRecordViewSet)
urlpatterns = router.urls
