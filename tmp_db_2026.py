from app import create_app
from models import db
from models.transaction import Transaction
from sqlalchemy import asc

app = create_app()
with app.app_context():
    future_txs = Transaction.query.filter(Transaction.is_deleted == False, Transaction.date >= '2026-01-01').order_by(Transaction.date.asc(), Transaction.created_at.asc()).all()
    print('future count', len(future_txs))
    for t in future_txs:
        print(t.id, t.date, t.type, float(t.amount), t.description, t.category_id, t.created_at, t.delete_reason)
