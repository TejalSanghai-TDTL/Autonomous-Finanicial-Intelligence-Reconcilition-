from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum

from apps.loans.models import Loan
from apps.bank_transactions.models import BankTransaction
from apps.reconciliation.models import ReconciliationResult
from apps.fraud_detection.models import FraudAlert
from apps.exceptions.models import ExceptionRecord

class DashboardAnalyticsView(APIView):
    def get(self, request):
        try:
            total_loans = Loan.objects.count()
            total_emi_amount = Loan.objects.aggregate(total=Sum('emi_amount'))['total'] or 0.0
            
            total_bank_txns = BankTransaction.objects.count()
            total_bank_amount = BankTransaction.objects.aggregate(total=Sum('amount'))['total'] or 0.0
            
            total_matches = ReconciliationResult.objects.filter(status='MATCHED').count()
            total_unmatched = ReconciliationResult.objects.filter(status='UNMATCHED').count()
            
            fraud_count = FraudAlert.objects.count()
            exception_count = ExceptionRecord.objects.count()
            
            # Calculate match rate safely
            total_reconciled = total_matches + total_unmatched
            match_rate = round((total_matches / total_reconciled) * 100, 2) if total_reconciled > 0 else 0.0

            return Response({
                "status": "success",
                "metrics": {
                    "total_loans_count": total_loans,
                    "total_loans_emi_volume": float(total_emi_amount),
                    "total_bank_transactions_count": total_bank_txns,
                    "total_bank_transactions_volume": float(total_bank_amount),
                    "reconciled_matches_count": total_matches,
                    "unmatched_exceptions_count": total_unmatched,
                    "match_rate_percentage": match_rate,
                    "fraud_alerts_triggered": fraud_count,
                    "pending_exceptions_review": exception_count
                }
            })
        except Exception as e:
            return Response({
                "status": "error",
                "message": f"Failed to gather real-time metrics: {str(e)}"
            }, status=500)

