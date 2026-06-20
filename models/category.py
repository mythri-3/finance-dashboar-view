from models import db
from sqlalchemy.orm import relationship


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    type = db.Column(db.String(10), nullable=False)
    color = db.Column(db.String(7), nullable=False)
    icon = db.Column(db.String(50), nullable=True)

    transactions = relationship('Transaction', back_populates='category', lazy='dynamic')

    def __repr__(self):
        return f'<Category {self.name}>'
