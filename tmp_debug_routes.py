from app import create_app
from models.transaction import Transaction

app = create_app()
with app.app_context():
    tx = Transaction.query.first()
    print('first_tx', tx.id if tx else None)
    client = app.test_client()
    history = client.get('/transactions/history')
    print('history status', history.status_code)
    print(history.data.decode('utf-8', errors='replace')[:2000])
    if tx:
        edit = client.get(f'/transactions/{tx.id}/edit')
        print('edit status', edit.status_code)
        print(edit.data.decode('utf-8', errors='replace')[:2000])
