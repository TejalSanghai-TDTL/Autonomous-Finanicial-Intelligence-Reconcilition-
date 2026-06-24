from rest_framework import viewsets
from .models import ExceptionRecord
from .serializers import ExceptionRecordSerializer

class ExceptionRecordViewSet(viewsets.ModelViewSet):
    queryset = ExceptionRecord.objects.all()
    serializer_class = ExceptionRecordSerializer
