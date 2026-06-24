import os
import joblib
import numpy as np
import logging
import time
from sklearn.ensemble import IsolationForest
from ai_config.settings import settings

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
