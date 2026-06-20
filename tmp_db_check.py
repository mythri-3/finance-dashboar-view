from app import create_app
from models import db
from models.transaction import Transaction
from sqlalchemy import func

app = create_app()
with app.app_context():
    latest = db.session.query(func.max(Transaction.date)).filter(Transaction.is_deleted == False).scalar()
    print('latest', latest)
    print('count', db.session.query(func.count(Transaction.id)).filter(Transaction.is_deleted == False).scalar())
    if latest:
        start = latest.replace(day=1)
        if latest.month == 12:
            end = latest.replace(year=latest.year + 1, month=1)
        else:
            end = latest.replace(month=latest.month + 1)
        income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.is_deleted == False,
            Transaction.type == 'income',
            Transaction.date >= start,
            Transaction.date < end
        ).scalar()
        expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.is_deleted == False,
            Transaction.type == 'expense',
            Transaction.date >= start,
            Transaction.date < end
        ).scalar()
        print('income', income, 'expense', expense)
