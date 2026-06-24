from rest_framework import serializers
from .models import ExceptionRecord

class ExceptionRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExceptionRecord
        fields = '__all__'
