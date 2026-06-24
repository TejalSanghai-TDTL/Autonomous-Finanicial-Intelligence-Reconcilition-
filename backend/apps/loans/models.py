import uuid
from django.db import models
from apps.uploaded_files.models import UploadedFile

class Loan(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    loan_account_no = models.CharField(max_length=100, db_index=True)
    customer_name = models.CharField(max_length=255, db_index=True)
    customer_phone = models.CharField(max_length=20, null=True, blank=True)
    emi_amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    branch = models.CharField(max_length=100, null=True, blank=True)
    loan_status = models.CharField(max_length=50)
    uploaded_file = models.ForeignKey(UploadedFile, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['loan_account_no', 'customer_name']),
        ]
