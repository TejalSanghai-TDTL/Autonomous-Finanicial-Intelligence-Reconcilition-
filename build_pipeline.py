import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\backend"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Update UploadedFile Model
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
    upload_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    validation_report = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "models.py"), uploaded_files_models)

# 2. Parsers
parsers_code = """
import pandas as pd

class FileParser:
    @staticmethod
    def parse(file_path):
        if file_path.endswith('.csv'):
            return pd.read_csv(file_path)
        elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            return pd.read_excel(file_path)
        else:
            raise ValueError("Unsupported file format. Only CSV and Excel are supported.")
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "parsers.py"), parsers_code)

# 3. Normalizers
normalizers_code = """
import pandas as pd
import re

class DataNormalizer:
    @staticmethod
    def normalize_customer_name(name):
        if pd.isna(name):
            return ""
        name = str(name).strip().upper()
        name = re.sub(r'[^A-Z0-9 ]', '', name)
        name = re.sub(r'\s+', ' ', name)
        return name

    @staticmethod
    def normalize_narration(text):
        if pd.isna(text):
            return ""
        text = str(text).strip().upper()
        text = re.sub(r'\s+', ' ', text)
        return text

    @staticmethod
    def normalize_date(date_val):
        try:
            return pd.to_datetime(date_val).date()
        except:
            return None

    @staticmethod
    def normalize_phone(phone):
        if pd.isna(phone):
            return ""
        return re.sub(r'\D', '', str(phone))

    @staticmethod
    def normalize_dataframe(df, file_type):
        df = df.copy()
        # Normalize column names
        df.columns = [str(c).strip().lower().replace(' ', '_') for c in df.columns]
        
        if file_type == 'LOAN_MASTER':
            if 'customer_name' in df.columns:
                df['customer_name'] = df['customer_name'].apply(DataNormalizer.normalize_customer_name)
            if 'customer_phone' in df.columns:
                df['customer_phone'] = df['customer_phone'].apply(DataNormalizer.normalize_phone)
            if 'due_date' in df.columns:
                df['due_date'] = df['due_date'].apply(DataNormalizer.normalize_date)
        elif file_type == 'BANK_STATEMENT':
            if 'description' in df.columns:
                df['description'] = df['description'].apply(DataNormalizer.normalize_narration)
            if 'transaction_date' in df.columns:
                df['transaction_date'] = df['transaction_date'].apply(DataNormalizer.normalize_date)
            if 'transaction_ref_no' in df.columns:
                df['transaction_ref_no'] = df['transaction_ref_no'].apply(lambda x: str(x).strip().upper() if not pd.isna(x) else "")
        return df
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "normalizers.py"), normalizers_code)

# 4. Validators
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
        
        # Check missing columns
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            errors.append(f"Missing required columns: {', '.join(missing_cols)}")
            return False, errors, df
            
        # Check empty rows
        initial_len = len(df)
        df = df.dropna(how='all')
        if len(df) < initial_len:
            errors.append(f"Removed {initial_len - len(df)} empty rows.")
            
        # Basic row level validations
        invalid_rows = []
        valid_indices = []
        for index, row in df.iterrows():
            is_row_valid = True
            if file_type == 'LOAN_MASTER':
                try:
                    float(row['emi_amount'])
                except:
                    invalid_rows.append({"row": index, "error": "Invalid EMI amount"})
                    is_row_valid = False
            elif file_type == 'BANK_STATEMENT':
                try:
                    float(row['amount'])
                except:
                    invalid_rows.append({"row": index, "error": "Invalid transaction amount"})
                    is_row_valid = False
            if is_row_valid:
                valid_indices.append(index)
                
        df = df.loc[valid_indices]
        return len(missing_cols) == 0, errors + invalid_rows, df
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "validators.py"), validators_code)

# 5. Duplicates
duplicates_code = """
import pandas as pd
from apps.bank_transactions.models import BankTransaction
from apps.loans.models import Loan

class DuplicateDetector:
    @staticmethod
    def remove_duplicates(df, file_type):
        errors = []
        initial_len = len(df)
        
        if file_type == 'BANK_STATEMENT':
            df = df.drop_duplicates(subset=['transaction_ref_no', 'transaction_date', 'amount'])
            if len(df) < initial_len:
                errors.append(f"Removed {initial_len - len(df)} duplicate transactions within the file.")
                
            # Check against DB
            existing_refs = BankTransaction.objects.filter(transaction_ref_no__in=df['transaction_ref_no'].tolist()).values_list('transaction_ref_no', flat=True)
            if existing_refs:
                df = df[~df['transaction_ref_no'].isin(existing_refs)]
                errors.append(f"Found and removed {len(existing_refs)} transactions already existing in the database.")
                
        elif file_type == 'LOAN_MASTER':
            df = df.drop_duplicates(subset=['loan_account_no'])
            if len(df) < initial_len:
                errors.append(f"Removed {initial_len - len(df)} duplicate loans within the file.")
                
            existing_loans = Loan.objects.filter(loan_account_no__in=df['loan_account_no'].tolist()).values_list('loan_account_no', flat=True)
            if existing_loans:
                df = df[~df['loan_account_no'].isin(existing_loans)]
                errors.append(f"Found and skipped {len(existing_loans)} loans already existing in the database.")

        return df, errors
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "duplicates.py"), duplicates_code)

# 6. Bulk Insert
bulk_insert_code = """
from apps.loans.models import Loan
from apps.bank_transactions.models import BankTransaction

class BulkInserter:
    @staticmethod
    def insert(df, file_type, uploaded_file):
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
            Loan.objects.bulk_create(loans, batch_size=1000)
            return len(loans)
            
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
            BankTransaction.objects.bulk_create(txns, batch_size=1000)
            return len(txns)
        return 0
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "bulk_insert.py"), bulk_insert_code)

# 7. Celery task
tasks_code = """
import traceback
from celery import shared_task
from .models import UploadedFile
from .services.parsers import FileParser
from .services.validators import FileValidator
from .services.normalizers import DataNormalizer
from .services.duplicates import DuplicateDetector
from .services.bulk_insert import BulkInserter

@shared_task
def process_uploaded_file(file_id, file_path):
    try:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        file_type = uploaded_file.file_type
        
        # 1. Parsing
        df = FileParser.parse(file_path)
        
        # 2. Normalization
        uploaded_file.upload_status = 'NORMALIZING'
        uploaded_file.save()
        df = DataNormalizer.normalize_dataframe(df, file_type)
        
        # 3. Validation
        uploaded_file.upload_status = 'VALIDATING'
        uploaded_file.save()
        is_valid, validation_errors, df = FileValidator.validate(df, file_type)
        
        if not is_valid and any('Missing required columns' in str(e) for e in validation_errors):
            uploaded_file.upload_status = 'FAILED'
            uploaded_file.validation_report = {"errors": validation_errors}
            uploaded_file.save()
            return

        # 4. Duplicate Detection
        df, duplicate_errors = DuplicateDetector.remove_duplicates(df, file_type)
        
        # 5. Bulk Insert
        uploaded_file.upload_status = 'PROCESSING'
        uploaded_file.save()
        inserted_count = BulkInserter.insert(df, file_type, uploaded_file)
        
        uploaded_file.upload_status = 'COMPLETED'
        uploaded_file.validation_report = {
            "validation_warnings": validation_errors,
            "duplicate_warnings": duplicate_errors,
            "inserted_records": inserted_count
        }
        uploaded_file.save()
        
        # TODO: Trigger celery reconciliation task here
        
    except Exception as e:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        uploaded_file.upload_status = 'FAILED'
        uploaded_file.validation_report = {"fatal_error": str(e), "traceback": traceback.format_exc()}
        uploaded_file.save()
"""
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "tasks.py"), tasks_code)
write_file(os.path.join(BASE_DIR, "apps", "uploaded_files", "services", "__init__.py"), "")
print("Pipeline built successfully!")
