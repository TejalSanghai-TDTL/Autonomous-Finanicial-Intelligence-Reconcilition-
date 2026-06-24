$ErrorActionPreference = "Stop"

# Create and activate venv
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install django djangorestframework djangorestframework-simplejwt celery redis psycopg2-binary django-filter pandas openpyxl django-cors-headers python-dotenv

# Create project structure
mkdir backend -Force | Out-Null
cd backend
django-admin startproject config .

# Create apps directory
mkdir apps -Force | Out-Null
cd apps
New-Item -Path __init__.py -ItemType File -Force | Out-Null

# Create all apps
$apps = @("authentication", "loans", "bank_transactions", "collections", "reconciliation", "fraud_detection", "exceptions", "audit_logs", "notifications", "reports", "uploaded_files")

foreach ($app in $apps) {
    django-admin startapp $app
}

Write-Host "Django project scaffolded successfully."
