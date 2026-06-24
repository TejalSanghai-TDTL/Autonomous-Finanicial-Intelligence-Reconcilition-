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
