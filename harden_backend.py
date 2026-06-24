import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\backend"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

def append_to_file(path, content):
    with open(path, "a", encoding="utf-8") as f:
        f.write("\n" + content.strip() + "\n")

# 1. Update config/settings.py (Logging, API Rate Limiting, File sizes)
settings_additions = """
# SECURITY & HARDENING
DATA_UPLOAD_MAX_MEMORY_SIZE = 104857600 # 100MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 104857600 # 100MB

# API THROTTLING
REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES'] = [
    'rest_framework.throttling.AnonRateThrottle',
    'rest_framework.throttling.UserRateThrottle'
]
REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {
    'anon': '100/day',
    'user': '1000/day'
}

# STRUCTURED LOGGING
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'django.log'),
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
"""
append_to_file(os.path.join(BASE_DIR, "config", "settings.py"), settings_additions)


# 2. Update UploadedFile Model (File Hashing)
uploaded_files_models = """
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
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "models.py"), uploaded_files_models)


# 3. Update Loans Model (Database Index Optimization)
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
    
    class Meta:
        indexes = [
            models.Index(fields=['loan_account_no', 'customer_name']),
        ]
"""
write_file(os.path.join(BASE_DIR, "apps", "loans", "models.py"), loans_models)


# 4. Update BankTransactions Model (Database Index Optimization)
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

    class Meta:
        indexes = [
            models.Index(fields=['transaction_ref_no', 'transaction_date']),
            models.Index(fields=['status']),
        ]
"""
write_file(os.path.join(BASE_DIR, "apps", "bank_transactions", "models.py"), bank_models)


# 5. Update Reconciliation Results Model (Indexes)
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
    
    class Meta:
        indexes = [
            models.Index(fields=['status', 'match_status']),
        ]
"""
write_file(os.path.join(BASE_DIR, "apps", "reconciliation", "models.py"), rec_models)


# 6. Parse logic (File hashing + streaming chunks)
parsers_code = """
import pandas as pd
import hashlib
import logging

logger = logging.getLogger('apps.uploaded_files.parsers')

class FileParser:
    @staticmethod
    def get_file_hash(file_path):
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    @staticmethod
    def parse_in_chunks(file_path, chunk_size=10000):
        logger.info(f"Initiating chunked parse for {file_path}")
        if file_path.endswith('.csv'):
            return pd.read_csv(file_path, chunksize=chunk_size)
        elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            # Load full excel into memory, then yield chunks
            df = pd.read_excel(file_path)
            def chunk_generator():
                for i in range(0, len(df), chunk_size):
                    yield df.iloc[i:i+chunk_size].copy()
            return chunk_generator()
        else:
            raise ValueError("Unsupported file format. Only CSV and Excel are supported.")
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "parsers.py"), parsers_code)


# 7. Validator logic (Validation Severity Levels)
validators_code = """
import pandas as pd

class FileValidator:
    REQUIRED_COLUMNS = {
        'LOAN_MASTER': ['loan_account_no', 'customer_name', 'emi_amount', 'due_date'],
        'BANK_STATEMENT': ['transaction_ref_no', 'transaction_date', 'amount', 'description']
    }

    @staticmethod
    def validate(df, file_type):
        errors = []
        required_cols = FileValidator.REQUIRED_COLUMNS.get(file_type, [])
        
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            errors.append({"severity": "CRITICAL", "message": f"Missing required columns: {', '.join(missing_cols)}"})
            return False, errors, df
            
        initial_len = len(df)
        df = df.dropna(how='all')
        if len(df) < initial_len:
            errors.append({"severity": "INFO", "message": f"Removed {initial_len - len(df)} empty rows."})
            
        invalid_rows = []
        valid_indices = []
        for index, row in df.iterrows():
            is_row_valid = True
            if file_type == 'LOAN_MASTER':
                try:
                    float(row['emi_amount'])
                except:
                    invalid_rows.append({"severity": "ERROR", "row": index, "message": "Invalid EMI amount"})
                    is_row_valid = False
            elif file_type == 'BANK_STATEMENT':
                try:
                    float(row['amount'])
                except:
                    invalid_rows.append({"severity": "ERROR", "row": index, "message": "Invalid transaction amount"})
                    is_row_valid = False
            if is_row_valid:
                valid_indices.append(index)
                
        df = df.loc[valid_indices]
        return len(missing_cols) == 0, errors + invalid_rows, df
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "validators.py"), validators_code)


# 8. Duplicate Detection logic
duplicates_code = """
import pandas as pd
from apps.bank_transactions.models import BankTransaction
from apps.loans.models import Loan
import logging

logger = logging.getLogger('apps.uploaded_files.duplicates')

class DuplicateDetector:
    @staticmethod
    def remove_duplicates(df, file_type):
        errors = []
        initial_len = len(df)
        
        if file_type == 'BANK_STATEMENT':
            df = df.drop_duplicates(subset=['transaction_ref_no', 'transaction_date', 'amount'])
            if len(df) < initial_len:
                errors.append({"severity": "WARNING", "message": f"Removed {initial_len - len(df)} duplicate transactions within the file."})
                
            existing_refs = BankTransaction.objects.filter(transaction_ref_no__in=df['transaction_ref_no'].tolist()).values_list('transaction_ref_no', flat=True)
            if existing_refs:
                df = df[~df['transaction_ref_no'].isin(existing_refs)]
                errors.append({"severity": "WARNING", "message": f"Found and removed {len(existing_refs)} transactions already existing in DB."})
                
        elif file_type == 'LOAN_MASTER':
            df = df.drop_duplicates(subset=['loan_account_no'])
            if len(df) < initial_len:
                errors.append({"severity": "WARNING", "message": f"Removed {initial_len - len(df)} duplicate loans within the file."})
                
            existing_loans = Loan.objects.filter(loan_account_no__in=df['loan_account_no'].tolist()).values_list('loan_account_no', flat=True)
            if existing_loans:
                df = df[~df['loan_account_no'].isin(existing_loans)]
                errors.append({"severity": "WARNING", "message": f"Found and skipped {len(existing_loans)} loans already existing in DB."})

        return df, errors
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "duplicates.py"), duplicates_code)


# 9. Bulk Inserter (Database Transaction Atomicity)
bulk_insert_code = """
from django.db import transaction
from apps.loans.models import Loan
from apps.bank_transactions.models import BankTransaction
import logging

logger = logging.getLogger('apps.uploaded_files.bulk_insert')

class BulkInserter:
    @staticmethod
    def insert(df, file_type, uploaded_file):
        inserted_count = 0
        try:
            with transaction.atomic():
                if file_type == 'LOAN_MASTER':
                    loans = []
                    for _, row in df.iterrows():
                        loans.append(Loan(
                            loan_account_no=row['loan_account_no'],
                            customer_name=row['customer_name'],
                            customer_phone=row.get('customer_phone', ''),
                            emi_amount=row['emi_amount'],
                            due_date=row['due_date'],
                            branch=row.get('branch', ''),
                            loan_status='ACTIVE',
                            uploaded_file=uploaded_file
                        ))
                    Loan.objects.bulk_create(loans, batch_size=2000)
                    inserted_count = len(loans)
                    
                elif file_type == 'BANK_STATEMENT':
                    txns = []
                    for _, row in df.iterrows():
                        txns.append(BankTransaction(
                            transaction_ref_no=row['transaction_ref_no'],
                            transaction_date=row['transaction_date'],
                            amount=row['amount'],
                            description=row['description'],
                            bank_name=row.get('bank_name', 'UNKNOWN'),
                            transaction_mode=row.get('transaction_mode', 'UNKNOWN'),
                            status='PENDING',
                            uploaded_file=uploaded_file
                        ))
                    BankTransaction.objects.bulk_create(txns, batch_size=2000)
                    inserted_count = len(txns)
        except Exception as e:
            logger.error(f"Bulk insert failed atomically: {e}")
            raise e
            
        return inserted_count
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "bulk_insert.py"), bulk_insert_code)


# 10. Celery Tasks (Chunking + trigger + logging + atomicity)
tasks_code = """
import traceback
import logging
from celery import shared_task
from django.db import transaction
from .models import UploadedFile
from .services.parsers import FileParser
from .services.validators import FileValidator
from .services.normalizers import DataNormalizer
from .services.duplicates import DuplicateDetector
from .services.bulk_insert import BulkInserter

logger = logging.getLogger('apps.uploaded_files.tasks')

@shared_task
def trigger_reconciliation(file_id):
    logger.info(f"Triggering reconciliation for file_id {file_id}")
    # TODO: Actual reconciliation AI logic goes here in the next phase
    pass

@shared_task
def process_uploaded_file(file_id, file_path):
    logger.info(f"Starting async ingestion for file_id {file_id}")
    try:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        file_type = uploaded_file.file_type
        
        # File Hashing
        file_hash = FileParser.get_file_hash(file_path)
        if UploadedFile.objects.filter(file_hash=file_hash).exclude(id=file_id).exists():
            uploaded_file.upload_status = 'FAILED'
            uploaded_file.validation_report = {"fatal_error": "Duplicate file detected based on SHA256 hash."}
            uploaded_file.save()
            logger.warning(f"File {file_path} rejected: Duplicate Hash.")
            return

        uploaded_file.file_hash = file_hash
        uploaded_file.save()
        
        chunk_iterator = FileParser.parse_in_chunks(file_path, chunk_size=10000)
        
        total_inserted = 0
        all_warnings = []
        
        for idx, chunk_df in enumerate(chunk_iterator):
            logger.info(f"Processing chunk {idx} for file_id {file_id}")
            
            # Normalization
            uploaded_file.upload_status = 'NORMALIZING'
            uploaded_file.save()
            chunk_df = DataNormalizer.normalize_dataframe(chunk_df, file_type)
            
            # Validation
            uploaded_file.upload_status = 'VALIDATING'
            uploaded_file.save()
            is_valid, validation_errors, chunk_df = FileValidator.validate(chunk_df, file_type)
            
            if not is_valid and any(err.get('severity') == 'CRITICAL' for err in validation_errors if isinstance(err, dict)):
                uploaded_file.upload_status = 'FAILED'
                uploaded_file.validation_report = {"errors": validation_errors}
                uploaded_file.save()
                logger.error(f"Validation failed fatally on chunk {idx} for file_id {file_id}")
                return

            all_warnings.extend(validation_errors)

            # Duplicate Detection
            chunk_df, duplicate_errors = DuplicateDetector.remove_duplicates(chunk_df, file_type)
            all_warnings.extend(duplicate_errors)
            
            # Bulk Insert
            uploaded_file.upload_status = 'PROCESSING'
            uploaded_file.save()
            
            inserted = BulkInserter.insert(chunk_df, file_type, uploaded_file)
            total_inserted += inserted
            
        uploaded_file.upload_status = 'COMPLETED'
        uploaded_file.validation_report = {
            "warnings": all_warnings,
            "inserted_records": total_inserted
        }
        uploaded_file.save()
        
        logger.info(f"File {file_id} processed successfully. Triggering Reconciliation.")
        
        # Trigger Reconciliation (Async)
        trigger_reconciliation.delay(file_id)
        
    except Exception as e:
        logger.error(f"Fatal error processing file_id {file_id}: {str(e)}", exc_info=True)
        uploaded_file = UploadedFile.objects.get(id=file_id)
        uploaded_file.upload_status = 'FAILED'
        uploaded_file.validation_report = {"fatal_error": str(e), "traceback": traceback.format_exc()}
        uploaded_file.save()
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "tasks.py"), tasks_code)

print("Backend hardening completed successfully!")
