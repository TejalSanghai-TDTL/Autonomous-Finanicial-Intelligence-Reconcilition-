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
