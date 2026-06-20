import json
from datetime import date
from flask import Blueprint, render_template
from sqlalchemy import func
from models.transaction import Transaction
from models.category import Category
from models import db


dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
def index():
    today = date.today()

    start_of_month = date(today.year, today.month, 1)
    if today.month == 12:
        next_month = date(today.year + 1, 1, 1)
    else:
        next_month = date(today.year, today.month + 1, 1)

    income_total = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.is_deleted == False,
        Transaction.type == 'income', Transaction.date >= start_of_month, Transaction.date < next_month
    ).scalar() or 0
    expense_total = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.is_deleted == False,
        Transaction.type == 'expense', Transaction.date >= start_of_month, Transaction.date < next_month
    ).scalar() or 0
    net_total = income_total - expense_total
    savings_rate = round((net_total / income_total * 100), 2) if income_total and income_total != 0 else 0
    current_month_label = today.strftime('%B %Y')

    category_data = []
    categories = Category.query.filter(Category.type == 'expense').order_by(Category.name).all()
    for category in categories:
        amount = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.category_id == category.id,
            Transaction.is_deleted == False,
            Transaction.type == 'expense',
            Transaction.date >= start_of_month,
            Transaction.date < next_month,
        ).scalar() or 0
        if amount and amount != 0:
            category_data.append({'label': category.name, 'value': float(amount), 'color': category.color})

    month_labels = [today.strftime('%b %Y')]
    income_points = [float(income_total)]
    expense_points = [float(expense_total)]

    recent_transactions = Transaction.query.filter(Transaction.is_deleted == False).order_by(Transaction.date.desc(), Transaction.created_at.desc()).limit(5).all()

    return render_template(
        'dashboard.html',
        income_total=income_total,
        expense_total=expense_total,
        net_total=net_total,
        savings_rate=savings_rate,
        chart_data=json.dumps({
            'labels': [item['label'] for item in category_data],
            'values': [item['value'] for item in category_data],
            'colors': [item['color'] for item in category_data],
            'months': month_labels,
            'income': income_points,
            'expense': expense_points,
        }),
        recent_transactions=recent_transactions,
        current_month_label=current_month_label,
    )
