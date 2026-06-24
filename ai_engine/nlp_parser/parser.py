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
        match = re.search(r'\b([A-Z0-9]{12,22})\b', text)
        return match.group(1) if match else None

    def extract_mobile(self, text):
        match = re.search(r'\b(\d{10})\b', text)
        return match.group(1) if match else None

    def extract_loan_account(self, text):
        match = re.search(r'\b(LN|LOAN|ACC)?\s*(\d{5,15})\b', text)
        return match.group(0).replace(" ", "") if match else None
        
    def _future_llm_hook(self, text):
        # HOOK: Architecture prepared for future LLM-based parsing (e.g., GPT/Llama)
        pass
        
    def _future_semantic_search_hook(self, text):
        # HOOK: Architecture prepared for vector embeddings and semantic search pipelines
        pass
