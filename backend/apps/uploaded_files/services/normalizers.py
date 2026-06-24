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
