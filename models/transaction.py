from datetime import datetime
from models import db
from sqlalchemy.orm import relationship


class Transaction(db.Model):
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    type = db.Column(db.String(10), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    is_deleted = db.Column(db.Boolean, nullable=False, default=False)
    deleted_at = db.Column(db.DateTime, nullable=True)
    delete_reason = db.Column(db.String(255), nullable=True)

    category = relationship('Category', back_populates='transactions')
    audits = relationship('TransactionAudit', back_populates='transaction', lazy='dynamic')

    def __repr__(self):
        return f'<Transaction {self.id} {self.type} {self.amount}>'


class TransactionAudit(db.Model):
    __tablename__ = 'transaction_audits'

    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), nullable=False)
    action = db.Column(db.String(20), nullable=False)
    reason = db.Column(db.String(255), nullable=True)
    changes = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    transaction = relationship('Transaction', back_populates='audits')

    def __repr__(self):
        return f'<TransactionAudit {self.id} {self.action} {self.transaction_id}>'
