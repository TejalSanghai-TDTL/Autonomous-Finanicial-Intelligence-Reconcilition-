import time
import logging
from ai_config.settings import settings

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
