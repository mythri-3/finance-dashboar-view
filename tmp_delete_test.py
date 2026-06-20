from app import create_app
from models import db
from models.category import Category
from models.transaction import Transaction
from datetime import date

app = create_app()
with app.app_context():
    cat = Category.query.filter_by(type='expense').first()
    if not cat:
        raise SystemExit('No expense category available')
    tx = Transaction(amount=10, type='expense', category_id=cat.id, description='Temp delete test', date=date.today())
    db.session.add(tx)
    db.session.commit()
    tx_id = tx.id
    print('created', tx_id)
    # Use Flask test client to delete transaction
    client = app.test_client()
    response = client.post(f'/transactions/{tx_id}/delete', data={'delete_reason': 'Testing deletion'})
    print('status', response.status_code)
    print('location', response.headers.get('Location'))
    tx = Transaction.query.get(tx_id)
    print('deleted?', tx.is_deleted, 'reason', tx.delete_reason)
