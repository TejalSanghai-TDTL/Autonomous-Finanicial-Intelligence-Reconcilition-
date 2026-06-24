import pandas as pd

class ExactMatcher:
    @staticmethod
    def match(loans_df, txns_df):
        # Vectorized exact matching
        # Matches exactly on Amount and either Loan ID or Transaction Ref in narration
        # Returns matched pairs
        
        loans_df['match_key'] = loans_df['emi_amount'].astype(float).round(2).astype(str)
        txns_df['match_key'] = txns_df['amount'].astype(float).round(2).astype(str)
        
        exact_matches = pd.merge(loans_df, txns_df, on='match_key', suffixes=('_loan', '_txn'))
        
        # Filter where loan account no matches exact txn ref or exists in description
        def is_exact_ref(row):
            loan_acc = str(row['loan_account_no']).upper()
            desc = str(row['description']).upper()
            ref = str(row['transaction_ref_no']).upper()
            return loan_acc == ref or loan_acc in desc

        if not exact_matches.empty:
            exact_matches['is_exact'] = exact_matches.apply(is_exact_ref, axis=1)
            exact_matches = exact_matches[exact_matches['is_exact'] == True]
            
        return exact_matches
