import uuid
from django.db import models
from apps.reconciliation.models import ReconciliationResult

class FraudAlert(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reconciliation = models.ForeignKey(ReconciliationResult, on_delete=models.CASCADE, null=True)
    alert_type = models.CharField(max_length=100)
    severity_score = models.DecimalField(max_digits=5, decimal_places=2)
    status = models.CharField(max_length=50, default='INVESTIGATING')
    created_at = models.DateTimeField(auto_now_add=True)
