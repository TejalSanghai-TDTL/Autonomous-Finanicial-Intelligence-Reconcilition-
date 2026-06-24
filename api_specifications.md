# Enterprise API Specifications Cheat Sheet

This document outlines the payloads, routes, headers, and responses for the entire **Autonomous Financial Intelligence Platform**.

---

## 1. Django REST Backend APIs (Port 8000)

All protected Django APIs require a JWT Authorization Header:
`Authorization: Bearer <your_access_token>`

### 🔑 Authentication / Login
*   **Route**: `POST /api/v1/auth/login/`
*   **Content-Type**: `application/json`
*   **Request Payload**:
```json
{
  "username": "analyst_user",
  "password": "securepassword123"
}
```
*   **Success Response (200 OK)**:
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "role": "ANALYST_USER",
  "username": "analyst_user"
}
```

---

### 📂 File Upload & Ingestion
*   **Route**: `POST /api/v1/files/upload/`
*   **Content-Type**: `multipart/form-data`
*   **Request Payload Parameters**:
    *   `file`: *(Binary payload of CSV/XLSX)*
    *   `file_type`: `"LOAN_MASTER"` or `"BANK_STATEMENT"`
*   **Success Response (201 Created)**:
```json
{
  "file_id": "8f2d593e-2b7e-405e-85a2-098863f684c9",
  "file_name": "loan_master.csv",
  "status": "VALIDATING",
  "message": "File successfully received and queued for ingestion."
}
```

---

### 📂 File Ingestion Status & Validation Tracking
*   **Route**: `GET /api/v1/files/<file_id>/status/`
*   **Success Response (200 OK)**:
```json
{
  "file_id": "8f2d593e-2b7e-405e-85a2-098863f684c9",
  "status": "COMPLETED",
  "records_count": 4201,
  "validation_report": {
    "is_valid": true,
    "warnings": 0,
    "errors": []
  }
}
```

---

### 📈 Dashboard Stats
*   **Route**: `GET /api/v1/dashboard/stats/`
*   **Success Response (200 OK)**:
```json
{
  "total_transactions": 142593,
  "match_rate": 94.2,
  "pending_exceptions": 842,
  "fraud_alerts": 14
}
```

---

## 2. FastAPI AI Engine APIs (Port 8001)

These microservice endpoints run high-performance AI inference and are parsed as pure JSON.

### 🧠 Trigger AI Matching Engine
*   **Route**: `POST /api/v1/reconcile/trigger`
*   **Content-Type**: `application/json`
*   **Request Payload**:
```json
{
  "loan_records": [
    {
      "loan_account_no": "LN001",
      "customer_name": "Rahul Kumar",
      "emi_amount": 15000.00
    }
  ],
  "bank_records": [
    {
      "transaction_ref_no": "UTR99827361",
      "amount": 15000.00,
      "description": "UPI RAHUL KUMAR LN001"
    }
  ]
}
```
*   **Success Response (200 OK)**:
```json
{
  "exact_matches": [
    {
      "loan_account_no": "LN001",
      "transaction_ref_no": "UTR99827361",
      "reconciliation_type": "AUTO_MATCH",
      "confidence_score": 100.0
    }
  ],
  "suggested_matches": [],
  "manual_review_cases": []
}
```

---

### 📝 NLP Narration Entity Parser
*   **Route**: `POST /api/v1/nlp/parse`
*   **Content-Type**: `application/json`
*   **Request Payload**:
```json
{
  "text": "UPI FROM RAHUL KUMAR AC LN001 MOB 9876543210"
}
```
*   **Success Response (200 OK)**:
```json
{
  "extracted": {
    "names": ["RAHUL KUMAR"],
    "loan_accounts": ["LN001"],
    "mobiles": ["9876543210"]
  }
}
```

---

### 🚨 Anomaly & Fraud Scan
*   **Route**: `POST /api/v1/fraud/scan`
*   **Content-Type**: `application/json`
*   **Request Payload**:
```json
{
  "transactions": [
    {
      "transaction_ref_no": "UTR1111222",
      "amount": 5000.00,
      "description": "SURESH GUPTA LN004"
    },
    {
      "transaction_ref_no": "UTR1111222",
      "amount": 5000.00,
      "description": "SURESH GUPTA LN004"
    }
  ]
}
```
*   **Success Response (200 OK)**:
```json
{
  "duplicate_utr_alerts": [
    {
      "alert_type": "DUPLICATE_UTR",
      "transaction_ref_no": "UTR1111222",
      "severity_score": 95.0,
      "reason": "Repeated UTR detected in the same processing batch."
    }
  ],
  "anomaly_alerts": []
}
```
