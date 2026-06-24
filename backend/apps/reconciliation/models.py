import uuid
from django.db import models
from apps.loans.models import Loan
from apps.bank_transactions.models import BankTransaction

class ReconciliationResult(models.Model):
    MATCH_CHOICES = (('EXACT', 'Exact'), ('PARTIAL', 'Partial'), ('MISMATCH', 'Mismatch'))
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('MATCHED', 'Matched'),
        ('EXCEPTION', 'Exception'),
        ('FRAUD_REVIEW', 'Fraud Review'),
        ('COMPLETED', 'Completed'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    transaction = models.ForeignKey(BankTransaction, on_delete=models.CASCADE)
    match_status = models.CharField(max_length=20, choices=MATCH_CHOICES)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2)
    ai_matching_metadata = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    matched_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['status', 'match_status']),
        ]
