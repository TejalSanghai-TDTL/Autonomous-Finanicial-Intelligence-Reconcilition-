class ReconciliationRulesEngine:
    @staticmethod
    def evaluate_1_to_1(loan, transaction):
        return loan['emi_amount'] == transaction['amount']

    @staticmethod
    def evaluate_1_to_many(loan, transactions):
        # Split payments - sum of transactions equals the loan emi
        total_paid = sum(t['amount'] for t in transactions)
        return total_paid == loan['emi_amount']

    @staticmethod
    def evaluate_many_to_1(loans, transaction):
        # Bulk payments - one transaction covers multiple loans
        total_due = sum(l['emi_amount'] for l in loans)
        return transaction['amount'] == total_due

    @staticmethod
    def detect_shortfall(loan, transaction):
        diff = loan['emi_amount'] - transaction['amount']
        if diff > 0:
            return {"type": "UNDERPAYMENT", "shortfall": diff}
        elif diff < 0:
            return {"type": "OVERPAYMENT", "excess": abs(diff)}
        return {"type": "EXACT", "diff": 0}
