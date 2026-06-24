from rest_framework.routers import DefaultRouter
from .views import BankTransactionViewSet

router = DefaultRouter()
router.register(r'', BankTransactionViewSet)
urlpatterns = router.urls
