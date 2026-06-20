from app import create_app
from datetime import date, timedelta

app = create_app()
with app.app_context():
    client = app.test_client()
    resp = client.get('/reports/data')
    print('status', resp.status_code)
    print('json keys:', list(resp.get_json().keys()) if resp.is_json else 'not json')
