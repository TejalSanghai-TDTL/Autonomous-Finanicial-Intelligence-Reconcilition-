from rest_framework import viewsets
from .models import BankTransaction
from .serializers import BankTransactionSerializer

class BankTransactionViewSet(viewsets.ModelViewSet):
    queryset = BankTransaction.objects.all()
    serializer_class = BankTransactionSerializer
    filterset_fields = ['transaction_ref_no', 'status', 'bank_name']
    search_fields = ['transaction_ref_no', 'description']
