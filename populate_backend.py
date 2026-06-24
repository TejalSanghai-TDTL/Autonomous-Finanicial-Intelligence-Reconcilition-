import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\backend"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Update config/settings.py
settings_content = """
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-replace-this'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_filters',
    
    # Local apps
    'apps.authentication',
    'apps.loans',
    'apps.bank_transactions',
    'apps.loan_collections',
    'apps.reconciliation',
    'apps.fraud_detection',
    'apps.exceptions',
    'apps.audit_logs',
    'apps.notifications',
    'apps.reports',
    'apps.uploaded_files',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.authentication.middleware.RBACMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'recon_db',
        'USER': 'postgres',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

AUTH_USER_MODEL = 'authentication.User'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 100,
}

from datetime import timedelta
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True,
}

CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
"""
write_file(os.path.join(BASE_DIR, "config", "settings.py"), settings_content)

# 2. Update config/urls.py
urls_content = """
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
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
]
"""
write_file(os.path.join(BASE_DIR, "config", "urls.py"), urls_content)

# Helper function
def create_app(app_name, models_code, serializers_code, views_code, urls_code):
    app_dir = os.path.join(BASE_DIR, "apps", app_name)
    write_file(os.path.join(app_dir, "models.py"), models_code)
    write_file(os.path.join(app_dir, "serializers.py"), serializers_code)
    write_file(os.path.join(app_dir, "views.py"), views_code)
    write_file(os.path.join(app_dir, "urls.py"), urls_code)
    app_config_name = "".join([word.capitalize() for word in app_name.split("_")])
    write_file(os.path.join(app_dir, "apps.py"), f'''
from django.apps import AppConfig

class {app_config_name}Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.{app_name}'
''')

# Authentication App
auth_models = """
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('SUPER_ADMIN', 'Super Admin'),
        ('OPERATIONS_ADMIN', 'Operations Admin'),
        ('AUDITOR', 'Auditor'),
        ('ANALYST_USER', 'Analyst User'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='ANALYST_USER')
"""
auth_serializers = """
from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'is_active')
"""
auth_views = """
from rest_framework import viewsets
from .models import User
from .serializers import UserSerializer

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
"""
auth_urls = """
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import UserViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
"""
create_app("authentication", auth_models, auth_serializers, auth_views, auth_urls)

rbac_middleware = """
from django.http import JsonResponse

class RBACMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)
"""
write_file(os.path.join(BASE_DIR, "apps", "authentication", "middleware.py"), rbac_middleware)

# Uploaded Files App
upl_models = """
import uuid
from django.db import models
from apps.authentication.models import User

class UploadedFile(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)
    upload_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
"""
upl_ser = """
from rest_framework import serializers
from .models import UploadedFile

class UploadedFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UploadedFile
        fields = '__all__'
"""
upl_views = """
from rest_framework import viewsets
from .models import UploadedFile
from .serializers import UploadedFileSerializer

class UploadedFileViewSet(viewsets.ModelViewSet):
    queryset = UploadedFile.objects.all()
    serializer_class = UploadedFileSerializer
"""
upl_urls = """
from rest_framework.routers import DefaultRouter
from .views import UploadedFileViewSet

router = DefaultRouter()
router.register(r'', UploadedFileViewSet)
urlpatterns = router.urls
"""
create_app("uploaded_files", upl_models, upl_ser, upl_views, upl_urls)

# Loans App
loans_models = """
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
"""
loans_ser = """
from rest_framework import serializers
from .models import Loan

class LoanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        fields = '__all__'
"""
loans_views = """
from rest_framework import viewsets
from .models import Loan
from .serializers import LoanSerializer

class LoanViewSet(viewsets.ModelViewSet):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer
    filterset_fields = ['loan_account_no', 'customer_name', 'loan_status']
    search_fields = ['loan_account_no', 'customer_name']
"""
loans_urls = """
from rest_framework.routers import DefaultRouter
from .views import LoanViewSet

router = DefaultRouter()
router.register(r'', LoanViewSet)
urlpatterns = router.urls
"""
create_app("loans", loans_models, loans_ser, loans_views, loans_urls)

# Bank Transactions App
bank_models = """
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
"""
bank_ser = """
from rest_framework import serializers
from .models import BankTransaction

class BankTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankTransaction
        fields = '__all__'
"""
bank_views = """
from rest_framework import viewsets
from .models import BankTransaction
from .serializers import BankTransactionSerializer

class BankTransactionViewSet(viewsets.ModelViewSet):
    queryset = BankTransaction.objects.all()
    serializer_class = BankTransactionSerializer
    filterset_fields = ['transaction_ref_no', 'status', 'bank_name']
    search_fields = ['transaction_ref_no', 'description']
"""
bank_urls = """
from rest_framework.routers import DefaultRouter
from .views import BankTransactionViewSet

router = DefaultRouter()
router.register(r'', BankTransactionViewSet)
urlpatterns = router.urls
"""
create_app("bank_transactions", bank_models, bank_ser, bank_views, bank_urls)

# Collections App
col_models = """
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
"""
col_ser = """
from rest_framework import serializers
from .models import Collection

class CollectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Collection
        fields = '__all__'
"""
col_views = """
from rest_framework import viewsets
from .models import Collection
from .serializers import CollectionSerializer

class CollectionViewSet(viewsets.ModelViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer
"""
col_urls = """
from rest_framework.routers import DefaultRouter
from .views import CollectionViewSet

router = DefaultRouter()
router.register(r'', CollectionViewSet)
urlpatterns = router.urls
"""
create_app("loan_collections", col_models, col_ser, col_views, col_urls)

# Reconciliation Results App
rec_models = """
import uuid
from django.db import models
from apps.loans.models import Loan
from apps.bank_transactions.models import BankTransaction

class ReconciliationResult(models.Model):
    MATCH_CHOICES = (('EXACT', 'Exact'), ('PARTIAL', 'Partial'), ('MISMATCH', 'Mismatch'))
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('MATCHED', 'Matched'),
        ('EXCEPTION', 'Exception'),
        ('FRAUD_REVIEW', 'Fraud Review'),
        ('COMPLETED', 'Completed'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    transaction = models.ForeignKey(BankTransaction, on_delete=models.CASCADE)
    match_status = models.CharField(max_length=20, choices=MATCH_CHOICES)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2)
    ai_matching_metadata = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    matched_at = models.DateTimeField(auto_now_add=True)
"""
rec_ser = """
from rest_framework import serializers
from .models import ReconciliationResult

class ReconciliationResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReconciliationResult
        fields = '__all__'
"""
rec_views = """
from rest_framework import viewsets
from .models import ReconciliationResult
from .serializers import ReconciliationResultSerializer

class ReconciliationResultViewSet(viewsets.ModelViewSet):
    queryset = ReconciliationResult.objects.all()
    serializer_class = ReconciliationResultSerializer
    filterset_fields = ['status', 'match_status']
"""
rec_urls = """
from rest_framework.routers import DefaultRouter
from .views import ReconciliationResultViewSet

router = DefaultRouter()
router.register(r'', ReconciliationResultViewSet)
urlpatterns = router.urls
"""
create_app("reconciliation", rec_models, rec_ser, rec_views, rec_urls)

# Exceptions App
exc_models = """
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
"""
exc_ser = """
from rest_framework import serializers
from .models import ExceptionRecord

class ExceptionRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExceptionRecord
        fields = '__all__'
"""
exc_views = """
from rest_framework import viewsets
from .models import ExceptionRecord
from .serializers import ExceptionRecordSerializer

class ExceptionRecordViewSet(viewsets.ModelViewSet):
    queryset = ExceptionRecord.objects.all()
    serializer_class = ExceptionRecordSerializer
"""
exc_urls = """
from rest_framework.routers import DefaultRouter
from .views import ExceptionRecordViewSet

router = DefaultRouter()
router.register(r'', ExceptionRecordViewSet)
urlpatterns = router.urls
"""
create_app("exceptions", exc_models, exc_ser, exc_views, exc_urls)

# Fraud Detection App
fraud_models = """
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
"""
fraud_ser = """
from rest_framework import serializers
from .models import FraudAlert

class FraudAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = FraudAlert
        fields = '__all__'
"""
fraud_views = """
from rest_framework import viewsets
from .models import FraudAlert
from .serializers import FraudAlertSerializer

class FraudAlertViewSet(viewsets.ModelViewSet):
    queryset = FraudAlert.objects.all()
    serializer_class = FraudAlertSerializer
"""
fraud_urls = """
from rest_framework.routers import DefaultRouter
from .views import FraudAlertViewSet

router = DefaultRouter()
router.register(r'', FraudAlertViewSet)
urlpatterns = router.urls
"""
create_app("fraud_detection", fraud_models, fraud_ser, fraud_views, fraud_urls)

# Audit Logs App
audit_models = """
import uuid
from django.db import models
from apps.authentication.models import User

class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=255)
    resource_type = models.CharField(max_length=100)
    resource_id = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
"""
audit_ser = """
from rest_framework import serializers
from .models import AuditLog

class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = '__all__'
"""
audit_views = """
from rest_framework import viewsets
from .models import AuditLog
from .serializers import AuditLogSerializer

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
"""
audit_urls = """
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet

router = DefaultRouter()
router.register(r'', AuditLogViewSet)
urlpatterns = router.urls
"""
create_app("audit_logs", audit_models, audit_ser, audit_views, audit_urls)

# Notifications App
notif_models = """
import uuid
from django.db import models

class Notification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    notification_type = models.CharField(max_length=50) # SMS, EMAIL, ALERT
    recipient = models.CharField(max_length=255)
    status = models.CharField(max_length=50)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
"""
notif_ser = """
from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
"""
notif_views = """
from rest_framework import viewsets
from .models import Notification
from .serializers import NotificationSerializer

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
"""
notif_urls = """
from rest_framework.routers import DefaultRouter
from .views import NotificationViewSet

router = DefaultRouter()
router.register(r'', NotificationViewSet)
urlpatterns = router.urls
"""
create_app("notifications", notif_models, notif_ser, notif_views, notif_urls)

# Reports App
rep_models = """
# No models for reports, mostly complex queries
"""
rep_ser = """
# Serializers for custom report outputs
"""
rep_views = """
from rest_framework.views import APIView
from rest_framework.response import Response

class DashboardAnalyticsView(APIView):
    def get(self, request):
        return Response({"metrics": "Dashboard data goes here"})
"""
rep_urls = """
from django.urls import path
from .views import DashboardAnalyticsView

urlpatterns = [
    path('dashboard/', DashboardAnalyticsView.as_view(), name='dashboard'),
]
"""
create_app("reports", rep_models, rep_ser, rep_views, rep_urls)

# Celery Setup in config
celery_content = """
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('recon_platform')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
"""
write_file(os.path.join(BASE_DIR, "config", "celery.py"), celery_content)

init_content = """
from .celery import app as celery_app

__all__ = ('celery_app',)
"""
write_file(os.path.join(BASE_DIR, "config", "__init__.py"), init_content)

print("All apps successfully populated!")
