from django.contrib import admin
from django.urls import path, include
from apps.reports.views import DashboardAnalyticsView

urlpatterns = [
    path('admin/', admin.site.urls),
    # Legacy /api/ mappings
    path('api/auth/', include('apps.authentication.urls')),
    path('api/loans/', include('apps.loans.urls')),
    path('api/bank_transactions/', include('apps.bank_transactions.urls')),
    path('api/loan_collections/', include('apps.loan_collections.urls')),
    path('api/reconciliation/', include('apps.reconciliation.urls')),
    path('api/fraud/', include('apps.fraud_detection.urls')),
    path('api/exceptions/', include('apps.exceptions.urls')),
    path('api/audit/', include('apps.audit_logs.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/reports/', include('apps.reports.urls')),
    path('api/uploads/', include('apps.uploaded_files.urls')),

    # Standard /api/v1/ mappings
    path('api/v1/auth/', include('apps.authentication.urls')),
    path('api/v1/loans/', include('apps.loans.urls')),
    path('api/v1/bank_transactions/', include('apps.bank_transactions.urls')),
    path('api/v1/loan_collections/', include('apps.loan_collections.urls')),
    path('api/v1/reconciliation/', include('apps.reconciliation.urls')),
    path('api/v1/fraud/', include('apps.fraud_detection.urls')),
    path('api/v1/exceptions/', include('apps.exceptions.urls')),
    path('api/v1/audit/', include('apps.audit_logs.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/reports/', include('apps.reports.urls')),
    path('api/v1/files/', include('apps.uploaded_files.urls')),
    path('api/v1/dashboard/stats/', DashboardAnalyticsView.as_view(), name='dashboard_stats'),
]
