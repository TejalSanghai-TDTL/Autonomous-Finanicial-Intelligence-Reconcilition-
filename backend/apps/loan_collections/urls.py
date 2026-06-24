from rest_framework.routers import DefaultRouter
from .views import CollectionViewSet

router = DefaultRouter()
router.register(r'', CollectionViewSet)
urlpatterns = router.urls
