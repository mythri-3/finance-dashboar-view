# FinanceFlow

A fully local personal finance dashboard built with Flask, PostgreSQL, SQLAlchemy, and Chart.js.

## Setup

1. Install Python 3.11+ and PostgreSQL 16.
2. Create a PostgreSQL database named `finance_dashboard` in pgAdmin.
3. Copy `.env.example` to `.env` and fill your credentials.
4. Create a virtual environment and activate it:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
5. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
6. Initialize and apply database migrations:
   ```powershell
   set FLASK_APP=app.py
   flask db init
   flask db migrate -m "initial schema"
   flask db upgrade
   ```
7. Run the app:
   ```powershell
   python app.py
   ```
8. Open http://localhost:5000

## Notes

- Use `pgAdmin` to manage your local database and verify the connection.
- The app seeds default income and expense categories on first startup.
- No authentication is included; this app is intended for local development only.
