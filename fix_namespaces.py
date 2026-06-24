import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\ai_engine"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# Move settings to ai_config to avoid Django namespace collision
ai_config_content = """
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
write_file(os.path.join(BASE_DIR, "ai_config", "settings.py"), ai_config_content)
write_file(os.path.join(BASE_DIR, "ai_config", "__init__.py"), "")

# Update imports in Scorer, Detector, and Matcher
scorer_path = os.path.join(BASE_DIR, "confidence_scoring", "scorer.py")
with open(scorer_path, "r", encoding="utf-8") as f:
    scorer_content = f.read()
scorer_content = scorer_content.replace("from config.settings import settings", "from ai_config.settings import settings")
write_file(scorer_path, scorer_content)

detector_path = os.path.join(BASE_DIR, "fraud_detection", "detector.py")
with open(detector_path, "r", encoding="utf-8") as f:
    detector_content = f.read()
detector_content = detector_content.replace("from config.settings import settings", "from ai_config.settings import settings")
write_file(detector_path, detector_content)

matcher_path = os.path.join(BASE_DIR, "fuzzy_matching", "matcher.py")
with open(matcher_path, "r", encoding="utf-8") as f:
    matcher_content = f.read()
matcher_content = matcher_content.replace("from config.settings import settings", "from ai_config.settings import settings")
write_file(matcher_path, matcher_content)

# Clean up the old config folder
try:
    old_settings = os.path.join(BASE_DIR, "config", "settings.py")
    if os.path.exists(old_settings):
        os.remove(old_settings)
    old_init = os.path.join(BASE_DIR, "config", "__init__.py")
    if os.path.exists(old_init):
        os.remove(old_init)
    os.rmdir(os.path.join(BASE_DIR, "config"))
except Exception as e:
    pass

print("Namespace fix applied successfully!")
