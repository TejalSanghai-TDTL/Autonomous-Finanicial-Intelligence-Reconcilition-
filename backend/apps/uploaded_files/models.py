import uuid
from django.db import models
from apps.authentication.models import User

class UploadedFile(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('VALIDATING', 'Validating'),
        ('NORMALIZING', 'Normalizing'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50) # 'LOAN_MASTER', 'BANK_STATEMENT'
    file_hash = models.CharField(max_length=64, unique=True, null=True, blank=True)
    upload_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    validation_report = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['upload_status']),
            models.Index(fields=['file_hash']),
        ]
