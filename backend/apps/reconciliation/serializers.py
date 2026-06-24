from rest_framework import serializers
from .models import ReconciliationResult
from apps.loans.models import Loan
from apps.bank_transactions.models import BankTransaction

class SimpleLoanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        fields = ('id', 'loan_account_no', 'customer_name', 'emi_amount', 'due_date', 'branch')

class SimpleBankTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankTransaction
        fields = ('id', 'transaction_ref_no', 'transaction_date', 'amount', 'description', 'bank_name', 'transaction_mode', 'status')

class ReconciliationResultSerializer(serializers.ModelSerializer):
    loan = SimpleLoanSerializer(read_only=True)
    transaction = SimpleBankTransactionSerializer(read_only=True)

    class Meta:
        model = ReconciliationResult
        fields = '__all__'
