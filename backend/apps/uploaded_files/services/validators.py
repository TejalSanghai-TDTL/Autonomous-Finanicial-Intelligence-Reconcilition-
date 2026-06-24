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
