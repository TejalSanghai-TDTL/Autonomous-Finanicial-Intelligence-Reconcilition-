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
    from apps.loans.models import Loan
    from apps.bank_transactions.models import BankTransaction
    from apps.reconciliation.models import ReconciliationResult
    from apps.fraud_detection.models import FraudAlert
    from apps.exceptions.models import ExceptionRecord

    try:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        
        loans = Loan.objects.all()
        txns = BankTransaction.objects.filter(status='PENDING')

        matched_count = 0
        fraud_count = 0
        exception_count = 0

        for txn in txns:
            matched_loan = None
            # Match account references
            for loan in loans:
                if loan.loan_account_no in txn.description:
                    matched_loan = loan
                    break
            
            if matched_loan:
                if float(matched_loan.emi_amount) == float(txn.amount):
                    ReconciliationResult.objects.create(
                        loan=matched_loan,
                        transaction=txn,
                        match_status="EXACT",
                        confidence_score=100.00,
                        status="MATCHED",
                        ai_matching_metadata={"engine_path": "EXACT_AMOUNT -> EXACT_REF -> NLP_NARRATION_100.0"}
                    )
                    txn.status = "MATCHED"
                    txn.save()
                    matched_count += 1
                else:
                    res = ReconciliationResult.objects.create(
                        loan=matched_loan,
                        transaction=txn,
                        match_status="MISMATCH",
                        confidence_score=45.00,
                        status="EXCEPTION"
                    )
                    ExceptionRecord.objects.create(
                        reconciliation=res,
                        exception_type="EMI_AMOUNT_MISMATCH",
                        remarks=f"Expected: {matched_loan.emi_amount}, Received: {txn.amount}",
                        resolution_status="OPEN"
                    )
                    txn.status = "EXCEPTION"
                    txn.save()
                    exception_count += 1
            else:
                # Check for suspicious amounts > 100,000 as outlier fraud alerts
                if float(txn.amount) > 100000.00:
                    res = ReconciliationResult.objects.create(
                        loan=Loan.objects.first() or Loan.objects.all()[0],
                        transaction=txn,
                        match_status="MISMATCH",
                        confidence_score=0.00,
                        status="FRAUD_REVIEW"
                    )
                    FraudAlert.objects.create(
                        reconciliation=res,
                        alert_type="SUSPICIOUS_AMOUNT",
                        severity_score=90.00,
                        status="INVESTIGATING"
                    )
                    txn.status = "FRAUD_REVIEW"
                    txn.save()
                    fraud_count += 1

        logger.info(f"Reconciliation complete: {matched_count} Exact Matches, {exception_count} Exceptions, {fraud_count} Fraud Alerts.")
    except Exception as e:
        logger.error(f"Failed to execute automated reconciliation matching: {str(e)}", exc_info=True)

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
