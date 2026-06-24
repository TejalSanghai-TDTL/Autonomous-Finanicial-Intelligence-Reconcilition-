from rapidfuzz import fuzz
import pandas as pd
import logging
import time
from ai_config.settings import settings

logger = logging.getLogger('ai_engine.fuzzy')

class FuzzyMatcher:
    def __init__(self):
        self.name_threshold = settings.FUZZY_NAME_THRESHOLD
        self.narration_threshold = settings.FUZZY_NARRATION_THRESHOLD

    def match_names(self, name1, name2):
        if not name1 or not name2:
            return 0.0
        return fuzz.token_sort_ratio(str(name1).upper(), str(name2).upper())

    def match_narration(self, keyword, narration):
        if not keyword or not narration:
            return 0.0
        return fuzz.partial_ratio(str(keyword).upper(), str(narration).upper())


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
