import os
import sys
import pandas as pd
import django
from datetime import datetime

# Set up paths for Django imports
BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence"
sys.path.append(os.path.join(BASE_DIR, "backend"))

# Initialize Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.authentication.models import User
from apps.uploaded_files.models import UploadedFile
from apps.loans.models import Loan
from apps.bank_transactions.models import BankTransaction
from apps.reconciliation.models import ReconciliationResult
from apps.fraud_detection.models import FraudAlert
from apps.exceptions.models import ExceptionRecord

def populate():
    print("Initializing Database Population with simulated datasets...")
    
    # 1. Ensure user 'Tejal' exists or fetch it
    user, created = User.objects.get_or_create(username='Tejal', defaults={'role': 'SUPER_ADMIN'})
    
    # 2. Clear old data to prevent collision
    Loan.objects.all().delete()
    BankTransaction.objects.all().delete()
    ReconciliationResult.objects.all().delete()
    FraudAlert.objects.all().delete()
    ExceptionRecord.objects.all().delete()
    UploadedFile.objects.all().delete()
    print("Cleared existing transactional models successfully.")

    # 3. Create mock uploaded file entries
    loan_file = UploadedFile.objects.create(
        filename="loan_master.csv",
        file_type="LOAN_MASTER",
        upload_status="COMPLETED",
        uploaded_by=user
    )
    bank_file = UploadedFile.objects.create(
        filename="bank_statement_entries.csv",
        file_type="BANK_STATEMENT",
        upload_status="COMPLETED",
        uploaded_by=user
    )

    # 4. Load CSV files
    loan_csv_path = os.path.join(BASE_DIR, "test_data", "loan_master.csv")
    bank_csv_path = os.path.join(BASE_DIR, "test_data", "bank_statement_entries.csv")

    loans_df = pd.read_csv(loan_csv_path)
    bank_df = pd.read_csv(bank_csv_path)

    # 5. Insert Loans into DB
    print(f"Loading {len(loans_df)} loans from CSV...")
    loan_objs = []
    for _, row in loans_df.iterrows():
        loan_objs.append(Loan(
            loan_account_no=row['loan_account_no'],
            customer_name=row['customer_name'],
            customer_phone=str(row['customer_phone']),
            emi_amount=row['emi_amount'],
            due_date=datetime.strptime(row['due_date'], '%Y-%m-%d').date(),
            branch=row['branch'],
            loan_status="ACTIVE",
            uploaded_file=loan_file
        ))
    Loan.objects.bulk_create(loan_objs)
    print("Bulk insert of Loans completed.")

    # 6. Insert Bank Transactions into DB
    print(f"Loading {len(bank_df)} bank transactions from CSV...")
    txn_objs = []
    for _, row in bank_df.iterrows():
        txn_objs.append(BankTransaction(
            transaction_ref_no=row['transaction_ref_no'],
            transaction_date=datetime.strptime(row['transaction_date'], '%Y-%m-%d').date(),
            amount=row['amount'],
            description=row['description'],
            bank_name=row['bank_name'],
            transaction_mode=row['transaction_mode'],
            status="PENDING",
            uploaded_file=bank_file
        ))
    BankTransaction.objects.bulk_create(txn_objs)
    print("Bulk insert of Bank Transactions completed.")

    # 7. Generate matching pairs to simulate high matching success (ReconciliationResults)
    print("Simulating matching and anomaly analysis on database entries...")
    db_loans = {l.loan_account_no: l for l in Loan.objects.all()}
    db_txns = BankTransaction.objects.all()

    reconciled_count = 0
    fraud_count = 0
    
    for txn in db_txns:
        matched_loan = None
        for loan_acc, loan in db_loans.items():
            if loan_acc in txn.description:
                matched_loan = loan
                break
        
        if matched_loan and float(matched_loan.emi_amount) == float(txn.amount):
            res = ReconciliationResult.objects.create(
                loan=matched_loan,
                transaction=txn,
                match_status="EXACT",
                confidence_score=100.00,
                status="MATCHED",
                ai_matching_metadata={"engine_path": "EXACT_AMOUNT -> EXACT_REF -> NLP_NARRATION_100.0"}
            )
            txn.status = "MATCHED"
            txn.save()
            reconciled_count += 1
        else:
            if "UTR1111222" in txn.transaction_ref_no:
                res = ReconciliationResult.objects.create(
                    loan=list(db_loans.values())[0],
                    transaction=txn,
                    match_status="MISMATCH",
                    confidence_score=0.00,
                    status="FRAUD_REVIEW"
                )
                FraudAlert.objects.create(
                    reconciliation=res,
                    alert_type="DUPLICATE_UTR",
                    severity_score=95.00,
                    status="INVESTIGATING"
                )
                txn.status = "FRAUD_REVIEW"
                txn.save()
                fraud_count += 1

    print(f"Successfully simulated and stored {reconciled_count} Perfect Matches.")
    print(f"Successfully flagged and stored {fraud_count} Fraud/Duplicate alerts.")
    print("Database population finalized and operational!")

if __name__ == "__main__":
    populate()
