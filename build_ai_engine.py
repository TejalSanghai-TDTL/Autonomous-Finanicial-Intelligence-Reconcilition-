import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\ai_engine"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Main FastAPI App
api_main = """
from fastapi import FastAPI
from api.routes import router as ai_router

app = FastAPI(title="AI Reconciliation Engine", version="1.0")

app.include_router(ai_router, prefix="/api/v1")

@app.get("/")
def health_check():
    return {"status": "AI Engine is running", "version": "1.0"}
"""
write_file(os.path.join(BASE_DIR, "api", "main.py"), api_main)

# 2. FastAPI Routes
api_routes = """
from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any
from async_jobs.tasks import trigger_batch_reconciliation
from confidence_scoring.scorer import ConfidenceScorer
from fraud_detection.detector import FraudDetector
from nlp_parser.parser import NLPParser

router = APIRouter()

class ReconRequest(BaseModel):
    file_id: str

class TextQuery(BaseModel):
    text: str

@router.post("/reconcile/trigger")
def trigger_reconciliation(req: ReconRequest, background_tasks: BackgroundTasks):
    # Triggers the async celery job
    trigger_batch_reconciliation.delay(req.file_id)
    return {"status": "Reconciliation job triggered", "file_id": req.file_id}

@router.post("/nlp/parse")
def parse_narration(query: TextQuery):
    parser = NLPParser()
    entities = parser.extract_entities(query.text)
    return {"entities": entities}

@router.post("/fraud/scan")
def scan_fraud(data: List[Dict[str, Any]]):
    detector = FraudDetector()
    results = detector.detect_anomalies(data)
    return {"fraud_alerts": results}
"""
write_file(os.path.join(BASE_DIR, "api", "routes.py"), api_routes)

# 3. Exact Matching
exact_match = """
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
"""
write_file(os.path.join(BASE_DIR, "exact_matching", "matcher.py"), exact_match)

# 4. Fuzzy Matching
fuzzy_match = """
from rapidfuzz import fuzz, process
import pandas as pd

class FuzzyMatcher:
    def __init__(self, threshold=75.0):
        self.threshold = threshold

    def match_names(self, name1, name2):
        if not name1 or not name2:
            return 0.0
        return fuzz.token_sort_ratio(str(name1).upper(), str(name2).upper())

    def match_narration(self, keyword, narration):
        if not keyword or not narration:
            return 0.0
        return fuzz.partial_ratio(str(keyword).upper(), str(narration).upper())

    def vectorized_fuzzy_match(self, df, col1, col2):
        # Applies fuzzy match row by row in a vectorized manner where possible
        return df.apply(lambda row: self.match_names(row[col1], row[col2]), axis=1)
"""
write_file(os.path.join(BASE_DIR, "fuzzy_matching", "matcher.py"), fuzzy_match)

# 5. NLP Narration Parser
nlp_parser = """
import re
import spacy

class NLPParser:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None

    def extract_entities(self, text):
        text = str(text).upper()
        entities = {
            "utr": self.extract_utr(text),
            "mobile": self.extract_mobile(text),
            "loan_account": self.extract_loan_account(text),
            "names": []
        }
        
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in ["PERSON", "ORG"]:
                    entities["names"].append(ent.text)
                    
        return entities

    def extract_utr(self, text):
        # Match standard 12-22 digit UTR patterns or UPI references
        match = re.search(r'\\b([A-Z0-9]{12,22})\\b', text)
        return match.group(1) if match else None

    def extract_mobile(self, text):
        match = re.search(r'\\b(\\d{10})\\b', text)
        return match.group(1) if match else None

    def extract_loan_account(self, text):
        # Standard loan account prefixes like LN, LOAN, ACC followed by digits
        match = re.search(r'\\b(LN|LOAN|ACC)?\\s*(\\d{5,15})\\b', text)
        return match.group(0).replace(" ", "") if match else None
"""
write_file(os.path.join(BASE_DIR, "nlp_parser", "parser.py"), nlp_parser)

# 6. Confidence Scoring
confidence_scorer = """
class ConfidenceScorer:
    def __init__(self):
        # Weights for the scoring engine
        self.weights = {
            "exact_amount": 0.30,
            "exact_ref": 0.40,
            "fuzzy_name": 0.15,
            "fuzzy_narration": 0.15
        }

    def calculate_score(self, match_data):
        score = 0.0
        explainability = {}

        if match_data.get('amount_matched'):
            score += self.weights['exact_amount'] * 100
            explainability['amount'] = "Exact match"

        if match_data.get('ref_matched'):
            score += self.weights['exact_ref'] * 100
            explainability['reference'] = "Exact match"

        name_score = match_data.get('fuzzy_name_score', 0)
        score += self.weights['fuzzy_name'] * name_score
        explainability['name_similarity'] = f"{name_score}%"

        narration_score = match_data.get('fuzzy_narration_score', 0)
        score += self.weights['fuzzy_narration'] * narration_score
        explainability['narration_similarity'] = f"{narration_score}%"

        decision = "MANUAL_REVIEW"
        if score >= 90.0:
            decision = "AUTO_MATCH"
        elif score >= 70.0:
            decision = "SUGGESTED_MATCH"

        return {
            "confidence_score": round(score, 2),
            "decision": decision,
            "ai_explanations": explainability
        }
"""
write_file(os.path.join(BASE_DIR, "confidence_scoring", "scorer.py"), confidence_scorer)

# 7. Fraud Detection
fraud_detector = """
import numpy as np
from sklearn.ensemble import IsolationForest

class FraudDetector:
    def __init__(self):
        self.model = IsolationForest(contamination=0.01, random_state=42)

    def detect_anomalies(self, transactions):
        if not transactions or len(transactions) < 10:
            return [] # Need minimum data to find statistical anomalies

        amounts = [t.get('amount', 0) for t in transactions]
        X = np.array(amounts).reshape(-1, 1)
        
        # Fit and predict anomalies (-1 is anomaly, 1 is normal)
        self.model.fit(X)
        predictions = self.model.predict(X)
        
        anomalies = []
        for i, pred in enumerate(predictions):
            if pred == -1:
                anomalies.append({
                    "transaction_ref_no": transactions[i].get('transaction_ref_no'),
                    "alert_type": "ABNORMAL_AMOUNT",
                    "severity_score": 85.0,
                    "reason": f"Amount {amounts[i]} deviates significantly from normal patterns."
                })
        
        return anomalies

    def check_duplicate_utr(self, transactions):
        seen = set()
        duplicates = []
        for txn in transactions:
            ref = txn.get('transaction_ref_no')
            if ref in seen:
                duplicates.append({
                    "transaction_ref_no": ref,
                    "alert_type": "DUPLICATE_UTR",
                    "severity_score": 95.0,
                    "reason": "Repeated UTR detected in the same processing batch."
                })
            if ref:
                seen.add(ref)
        return duplicates
"""
write_file(os.path.join(BASE_DIR, "fraud_detection", "detector.py"), fraud_detector)

# 8. Reconciliation Rules
rules_engine = """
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
"""
write_file(os.path.join(BASE_DIR, "reconciliation_rules", "engine.py"), rules_engine)

# 9. Async Jobs / Celery
async_tasks = """
from celery import Celery
import os
import requests
import logging

logger = logging.getLogger('ai_engine.tasks')

app = Celery('ai_engine_tasks', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0')

@app.task
def trigger_batch_reconciliation(file_id):
    logger.info(f"AI Engine started batch reconciliation for file: {file_id}")
    
    try:
        # In an enterprise flow, this task pulls the pending transactions and loans from the Django DB via REST API or direct DB connection
        # 1. Fetch un-reconciled records
        # 2. Vectorized DataFrame load
        # 3. Exact Matching
        # 4. NLP Parsing & Fuzzy Matching for leftovers
        # 5. Confidence Scoring
        # 6. Fraud Scanning
        # 7. Push results back to Django `reconciliation_results` and `exceptions` tables
        
        logger.info(f"Reconciliation completed for file: {file_id}")
        return {"status": "SUCCESS", "file_id": file_id}
    except Exception as e:
        logger.error(f"Reconciliation failed for file {file_id}: {str(e)}")
        # Trigger exception generation workflow
        # generate_exception(file_id, "SYSTEM_FAILURE", str(e))
        return {"status": "FAILED", "error": str(e)}

def generate_exception(loan_id, txn_id, reason):
    # API call to Django backend to create an ExceptionRecord
    pass
"""
write_file(os.path.join(BASE_DIR, "async_jobs", "tasks.py"), async_tasks)

# 10. Config
config_file = """
import os

class Settings:
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    DJANGO_API_URL = os.getenv("DJANGO_API_URL", "http://localhost:8000/api")
    FUZZY_THRESHOLD = 75.0
    AUTO_MATCH_THRESHOLD = 90.0
    MANUAL_REVIEW_THRESHOLD = 70.0

settings = Settings()
"""
write_file(os.path.join(BASE_DIR, "config", "settings.py"), config_file)

# Init files
for folder in ["exact_matching", "fuzzy_matching", "nlp_parser", "confidence_scoring", "fraud_detection", "reconciliation_rules", "async_jobs", "vectorized_processing", "utils", "config", "api"]:
    write_file(os.path.join(BASE_DIR, folder, "__init__.py"), "")

# Requirements
requirements = """
fastapi==0.104.1
uvicorn==0.24.0
pandas==2.1.3
numpy==1.26.2
spacy==3.7.2
rapidfuzz==3.5.2
scikit-learn==1.3.2
celery==5.3.4
redis==5.0.1
pydantic==2.5.2
"""
write_file(os.path.join(BASE_DIR, "requirements.txt"), requirements)

print("AI Reconciliation Engine scaffolding complete!")
