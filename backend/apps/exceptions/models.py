import uuid
from django.db import models
from apps.authentication.models import User
from apps.reconciliation.models import ReconciliationResult

class ExceptionRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reconciliation = models.ForeignKey(ReconciliationResult, on_delete=models.CASCADE)
    exception_type = models.CharField(max_length=100)
    resolution_status = models.CharField(max_length=50, default='OPEN')
    remarks = models.TextField(blank=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
