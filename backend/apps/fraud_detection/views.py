from rest_framework import viewsets
from .models import FraudAlert
from .serializers import FraudAlertSerializer

class FraudAlertViewSet(viewsets.ModelViewSet):
    queryset = FraudAlert.objects.all()
    serializer_class = FraudAlertSerializer
