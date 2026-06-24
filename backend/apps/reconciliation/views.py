from rest_framework import viewsets
from .models import ReconciliationResult
from .serializers import ReconciliationResultSerializer

class ReconciliationResultViewSet(viewsets.ModelViewSet):
    queryset = ReconciliationResult.objects.all()
    serializer_class = ReconciliationResultSerializer
    filterset_fields = ['status', 'match_status']
