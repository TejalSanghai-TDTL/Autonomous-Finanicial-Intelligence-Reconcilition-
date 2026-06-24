import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\ai_engine"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Config Management
config_file = """
import os

class Settings:
    # Infrastructure
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    DJANGO_API_URL = os.getenv("DJANGO_API_URL", "http://localhost:8000/api")
    
    # AI Thresholds
    FUZZY_NAME_THRESHOLD = float(os.getenv("FUZZY_NAME_THRESHOLD", "75.0"))
    FUZZY_NARRATION_THRESHOLD = float(os.getenv("FUZZY_NARRATION_THRESHOLD", "75.0"))
    AUTO_MATCH_THRESHOLD = float(os.getenv("AUTO_MATCH_THRESHOLD", "90.0"))
    MANUAL_REVIEW_THRESHOLD = float(os.getenv("MANUAL_REVIEW_THRESHOLD", "70.0"))
    FRAUD_ANOMALY_CONTAMINATION = float(os.getenv("FRAUD_ANOMALY_CONTAMINATION", "0.01"))
    
    # AI Weights
    WEIGHT_EXACT_AMOUNT = float(os.getenv("WEIGHT_EXACT_AMOUNT", "0.30"))
    WEIGHT_EXACT_REF = float(os.getenv("WEIGHT_EXACT_REF", "0.40"))
    WEIGHT_FUZZY_NAME = float(os.getenv("WEIGHT_FUZZY_NAME", "0.15"))
    WEIGHT_FUZZY_NARRATION = float(os.getenv("WEIGHT_FUZZY_NARRATION", "0.15"))

settings = Settings()
"""
write_file(os.path.join(BASE_DIR, "config", "settings.py"), config_file)

# 2. Fraud Detector
fraud_detector = """
import os
import joblib
import numpy as np
import logging
import time
from sklearn.ensemble import IsolationForest
from config.settings import settings

logger = logging.getLogger('ai_engine.fraud_detector')

class FraudDetector:
    MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
    MODEL_PATH = os.path.join(MODEL_DIR, "isolation_forest.joblib")

    def __init__(self):
        os.makedirs(self.MODEL_DIR, exist_ok=True)
        self.model = self._load_or_train_model()

    def _load_or_train_model(self):
        if os.path.exists(self.MODEL_PATH):
            try:
                return joblib.load(self.MODEL_PATH)
            except Exception as e:
                logger.error(f"Failed to load fraud model: {e}")
                
        return IsolationForest(contamination=settings.FRAUD_ANOMALY_CONTAMINATION, random_state=42)

    def train_and_save(self, transactions):
        try:
            amounts = [t.get('amount', 0) for t in transactions if t.get('amount') is not None]
            if len(amounts) < 50:
                logger.warning("Not enough data to train anomaly detection model.")
                return False
                
            X = np.array(amounts).reshape(-1, 1)
            self.model.fit(X)
            joblib.dump(self.model, self.MODEL_PATH)
            logger.info("Fraud anomaly model trained and persisted.")
            return True
        except Exception as e:
            logger.error(f"Model training failed: {e}")
            return False

    def detect_anomalies(self, transactions):
        start_time = time.time()
        anomalies = []
        try:
            if not transactions or len(transactions) < 10:
                return anomalies

            amounts = [t.get('amount', 0) for t in transactions]
            X = np.array(amounts).reshape(-1, 1)
            
            predictions = self.model.predict(X)
            
            for i, pred in enumerate(predictions):
                if pred == -1:
                    anomalies.append({
                        "transaction_ref_no": transactions[i].get('transaction_ref_no'),
                        "alert_type": "ABNORMAL_AMOUNT",
                        "severity_score": 85.0,
                        "reason": f"Amount {amounts[i]} deviates significantly from normal patterns."
                    })
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
            
        logger.info(f"Anomaly detection completed in {time.time() - start_time:.4f}s")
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

# 3. Confidence Scorer
confidence_scorer = """
import time
import logging
from config.settings import settings

logger = logging.getLogger('ai_engine.scorer')

class ConfidenceScorer:
    def __init__(self):
        self.weights = {
            "exact_amount": settings.WEIGHT_EXACT_AMOUNT,
            "exact_ref": settings.WEIGHT_EXACT_REF,
            "fuzzy_name": settings.WEIGHT_FUZZY_NAME,
            "fuzzy_narration": settings.WEIGHT_FUZZY_NARRATION
        }

    def generate_standardized_metadata(self, score, decision, match_data, trace_path):
        return {
            "decision": decision,
            "confidence_score": round(score, 2),
            "traceability": {
                "engine_path": trace_path,
                "timestamp": time.time()
            },
            "scoring_breakdown": {
                "amount_match": match_data.get('amount_matched', False),
                "ref_match": match_data.get('ref_matched', False),
                "name_similarity": match_data.get('fuzzy_name_score', 0),
                "narration_similarity": match_data.get('fuzzy_narration_score', 0)
            },
            "matching_factors": match_data.get('extracted_entities', {})
        }

    def calculate_score(self, match_data):
        start_time = time.time()
        try:
            score = 0.0
            trace_path = []

            if match_data.get('amount_matched'):
                score += self.weights['exact_amount'] * 100
                trace_path.append("EXACT_AMOUNT")

            if match_data.get('ref_matched'):
                score += self.weights['exact_ref'] * 100
                trace_path.append("EXACT_REF")

            name_score = match_data.get('fuzzy_name_score', 0)
            if name_score > 0:
                score += self.weights['fuzzy_name'] * name_score
                trace_path.append(f"FUZZY_NAME_{name_score}")

            narration_score = match_data.get('fuzzy_narration_score', 0)
            if narration_score > 0:
                score += self.weights['fuzzy_narration'] * narration_score
                trace_path.append(f"NLP_NARRATION_{narration_score}")

            decision = "MANUAL_REVIEW"
            if score >= settings.AUTO_MATCH_THRESHOLD:
                decision = "AUTO_MATCH"
            elif score >= settings.MANUAL_REVIEW_THRESHOLD:
                decision = "SUGGESTED_MATCH"

            metadata = self.generate_standardized_metadata(score, decision, match_data, " -> ".join(trace_path))
            
            logger.info(f"Scoring completed in {time.time() - start_time:.4f}s")
            return metadata
            
        except Exception as e:
            logger.error(f"Confidence scoring failed: {e}")
            return {"decision": "MANUAL_REVIEW", "confidence_score": 0.0, "error": str(e)}
"""
write_file(os.path.join(BASE_DIR, "confidence_scoring", "scorer.py"), confidence_scorer)

# 4. Fuzzy Matching
fuzzy_match = """
from rapidfuzz import fuzz
import pandas as pd
import logging
import time
from config.settings import settings

logger = logging.getLogger('ai_engine.fuzzy')

class FuzzyMatcher:
    def __init__(self):
        self.name_threshold = settings.FUZZY_NAME_THRESHOLD
        self.narration_threshold = settings.FUZZY_NARRATION_THRESHOLD

    def match_names(self, name1, name2):
        if not name1 or not name2:
            return 0.0
        return fuzz.token_sort_ratio(str(name1).upper(), str(name2).upper())

    def vectorized_fuzzy_match(self, df, col1, col2, score_col_name):
        start_time = time.time()
        try:
            c1_vals = df[col1].astype(str).str.upper().values
            c2_vals = df[col2].astype(str).str.upper().values
            
            scores = [fuzz.token_sort_ratio(n1, n2) if n1 and n2 else 0.0 for n1, n2 in zip(c1_vals, c2_vals)]
            df[score_col_name] = scores
            
            logger.info(f"Vectorized fuzzy match processed {len(df)} rows in {time.time() - start_time:.4f}s")
        except Exception as e:
            logger.error(f"Fuzzy match vectorization failed: {e}")
            df[score_col_name] = 0.0
        return df
"""
write_file(os.path.join(BASE_DIR, "fuzzy_matching", "matcher.py"), fuzzy_match)

# 5. NLP Parser
nlp_parser = """
import re
import spacy
import logging
import time

logger = logging.getLogger('ai_engine.nlp')

class NLPParser:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except Exception as e:
            logger.warning(f"SpaCy model load failed, falling back to Regex only: {e}")
            self.nlp = None

    def extract_entities(self, text):
        start_time = time.time()
        try:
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
                        
            logger.info(f"NLP entity extraction completed in {time.time() - start_time:.4f}s")
            return entities
        except Exception as e:
            logger.error(f"NLP extraction failed: {e}")
            return {"error": str(e)}

    def extract_utr(self, text):
        match = re.search(r'\\b([A-Z0-9]{12,22})\\b', text)
        return match.group(1) if match else None

    def extract_mobile(self, text):
        match = re.search(r'\\b(\\d{10})\\b', text)
        return match.group(1) if match else None

    def extract_loan_account(self, text):
        match = re.search(r'\\b(LN|LOAN|ACC)?\\s*(\\d{5,15})\\b', text)
        return match.group(0).replace(" ", "") if match else None
        
    def _future_llm_hook(self, text):
        # HOOK: Architecture prepared for future LLM-based parsing (e.g., GPT/Llama)
        pass
        
    def _future_semantic_search_hook(self, text):
        # HOOK: Architecture prepared for vector embeddings and semantic search pipelines
        pass
"""
write_file(os.path.join(BASE_DIR, "nlp_parser", "parser.py"), nlp_parser)

print("AI engine enterprise hardening completed successfully!")
