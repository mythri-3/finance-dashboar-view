from app import create_app
from models import db
from models.transaction import Transaction
from sqlalchemy import desc

app = create_app()
with app.app_context():
    txs = Transaction.query.filter(Transaction.is_deleted == False).order_by(Transaction.date.desc(), Transaction.created_at.desc()).limit(20).all()
    for t in txs:
        print(t.id, t.date, t.type, float(t.amount), t.description, t.category_id)
