from rest_framework import serializers
from .models import FraudAlert
from apps.reconciliation.serializers import ReconciliationResultSerializer

class FraudAlertSerializer(serializers.ModelSerializer):
    reconciliation = ReconciliationResultSerializer(read_only=True)

    class Meta:
        model = FraudAlert
        fields = '__all__'
