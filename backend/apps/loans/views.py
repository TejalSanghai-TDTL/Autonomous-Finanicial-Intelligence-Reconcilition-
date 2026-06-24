from rest_framework import viewsets
from .models import Loan
from .serializers import LoanSerializer

class LoanViewSet(viewsets.ModelViewSet):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer
    filterset_fields = ['loan_account_no', 'customer_name', 'loan_status']
    search_fields = ['loan_account_no', 'customer_name']
