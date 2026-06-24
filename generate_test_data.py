import csv
import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\test_data"
os.makedirs(BASE_DIR, exist_ok=True)

# 1. Generate Loan Master CSV
loan_master_headers = ["loan_account_no", "customer_name", "customer_phone", "emi_amount", "due_date", "branch"]
loan_master_rows = [
    ["LN001", "Rahul Kumar", "9876543210", "15000.00", "2026-05-15", "New Delhi"],
    ["LN002", "Priya Sharma", "9123456780", "25000.00", "2026-05-15", "Mumbai"],
    ["LN003", "Amit Patel", "9988776655", "10000.00", "2026-05-15", "Gujarat"],
    ["LN004", "Suresh Gupta", "9871234567", "5000.00", "2026-05-15", "Chennai"]
]

with open(os.path.join(BASE_DIR, "loan_master.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(loan_master_headers)
    writer.writerows(loan_master_rows)

# 2. Generate Bank Statement Entries CSV
bank_statement_headers = ["transaction_ref_no", "transaction_date", "amount", "description", "bank_name", "transaction_mode"]
bank_statement_rows = [
    ["UTR99827361", "2026-05-15", "15000.00", "UPI RAHUL KUMAR LN001", "SBI", "UPI"], # Exact
    ["UTR881923X", "2026-05-15", "25000.00", "NEFT PRIYA SHAR LN002", "HDFC", "NEFT"], # Fuzzy Name
    ["UTR9901827", "2026-05-15", "10000.00", "AMIT P LN003", "ICICI", "UPI"], # Underpayment/Shortened
    ["UTR1111222", "2026-05-15", "5000.00", "SURESH GUPTA LN004", "SBI", "UPI"], # Duplicate UTR - 1
    ["UTR1111222", "2026-05-15", "5000.00", "SURESH GUPTA LN004", "SBI", "UPI"], # Duplicate UTR - 2 (Fraud trigger)
    ["UTR9999999", "2026-05-15", "990000.00", "SUSPICIOUS LARGE AMOUNT", "SBI", "UPI"] # Anomaly trigger
]

with open(os.path.join(BASE_DIR, "bank_statement_entries.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(bank_statement_headers)
    writer.writerows(bank_statement_rows)

print("Test datasets generated successfully at", BASE_DIR)
