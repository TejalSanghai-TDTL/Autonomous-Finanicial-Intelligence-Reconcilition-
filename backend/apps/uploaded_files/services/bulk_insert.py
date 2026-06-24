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
