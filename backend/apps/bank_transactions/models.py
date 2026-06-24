import uuid
from django.db import models
from apps.uploaded_files.models import UploadedFile

class BankTransaction(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('MATCHED', 'Matched'),
        ('EXCEPTION', 'Exception'),
        ('FRAUD_REVIEW', 'Fraud Review'),
        ('COMPLETED', 'Completed'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transaction_ref_no = models.CharField(max_length=100, db_index=True)
    transaction_date = models.DateField(db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()
    bank_name = models.CharField(max_length=100)
    transaction_mode = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    uploaded_file = models.ForeignKey(UploadedFile, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['transaction_ref_no', 'transaction_date']),
            models.Index(fields=['status']),
        ]
