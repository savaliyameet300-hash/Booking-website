# Wayfarer

A Django booking-site prototype for comparing bus, train, and flight journeys. Search results are sample data; selecting a fare stores a demo reservation in the local SQLite database. The prototype does not connect to travel operators or collect payment.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/.