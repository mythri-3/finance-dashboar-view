from app import create_app
from models import db
from models.transaction import Transaction

app = create_app()
with app.app_context():
    tx = Transaction.query.filter_by(id=266).first()
    if tx:
        print('Deleting transaction', tx.id, tx.date, tx.type, float(tx.amount), tx.description)
        db.session.delete(tx)
        db.session.commit()
    else:
        print('Transaction 266 not found')
