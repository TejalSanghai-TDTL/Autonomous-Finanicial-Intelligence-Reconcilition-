import uuid
from django.db import models
from apps.loans.models import Loan

class Collection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    collection_mode = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    collection_agent = models.CharField(max_length=100)
    collected_at = models.DateTimeField()
