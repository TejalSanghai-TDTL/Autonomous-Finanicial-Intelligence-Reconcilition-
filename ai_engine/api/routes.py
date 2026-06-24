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
