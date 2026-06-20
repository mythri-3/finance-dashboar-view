import json
from datetime import date, datetime
from flask import Blueprint, render_template, request
from models import db
from models.transaction import Transaction
from models.category import Category

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


def calculate_month_end_forecast(start_date, end_date, selected_categories):
    # estimate savings for the current month based on average daily net over the selected period
    today = date.today()
    if end_date < start_date:
        end_date = start_date

    query = db.session.query(db.func.coalesce(db.func.sum(Transaction.amount), 0))
    query = query.filter(Transaction.is_deleted == False, Transaction.date >= start_date, Transaction.date <= end_date)
    if selected_categories:
        query = query.filter(Transaction.category_id.in_(selected_categories))

    income_total = query.filter(Transaction.type == 'income').scalar() or 0
    expense_total = query.filter(Transaction.type == 'expense').scalar() or 0
    net_total = float(income_total - expense_total)

    total_days = (end_date - start_date).days + 1
    avg_daily_net = net_total / total_days if total_days else 0

    current_month_start = date(today.year, today.month, 1)
    if today.month == 12:
        next_month_start = date(today.year + 1, 1, 1)
    else:
        next_month_start = date(today.year, today.month + 1, 1)
    current_month_days = (next_month_start - current_month_start).days
    days_passed = (today - current_month_start).days + 1
    days_remaining = max(current_month_days - days_passed, 0)

    estimated_month_end_net = None
    if current_month_days > 0:
        estimated_month_end_net = float(net_total) + avg_daily_net * days_remaining

    return {
        'avg_daily_net': avg_daily_net,
        'days_remaining': days_remaining,
        'estimated_month_end_net': estimated_month_end_net,
        'current_month_label': today.strftime('%B %Y'),
    }


@reports_bp.route('/')
def index():
    today = date.today()
    start_param = request.args.get('start')
    end_param = request.args.get('end')
    # Accept either multiple query params or a single comma-separated string
    raw_cats = request.args.getlist('categories')
    if len(raw_cats) == 1 and raw_cats[0] and ',' in raw_cats[0]:
        items = [x.strip() for x in raw_cats[0].split(',') if x.strip()]
    else:
        items = [x for x in raw_cats if x is not None and x != '']

    if 'all' in items or not items:
        selected_categories = []
    else:
        selected_categories = [int(x) for x in items if x.strip().isdigit()]

    if start_param:
        start_date = datetime.fromisoformat(start_param).date()
    else:
        start_date = date(today.year - 1, today.month, 1)

    if end_param:
        end_date = datetime.fromisoformat(end_param).date()
    else:
        end_date = today

    if end_date < start_date:
        end_date = start_date

    trend = []
    current = date(start_date.year, start_date.month, 1)
    while current <= end_date:
        if current.month == 12:
            month_end = date(current.year + 1, 1, 1)
        else:
            month_end = date(current.year, current.month + 1, 1)

        query = db.session.query(db.func.coalesce(db.func.sum(Transaction.amount), 0))
        query = query.filter(Transaction.is_deleted == False, Transaction.date >= current, Transaction.date < month_end)
        if selected_categories:
            query = query.filter(Transaction.category_id.in_(selected_categories))
        income_value = query.filter(Transaction.type == 'income').scalar() or 0
        expense_value = query.filter(Transaction.type == 'expense').scalar() or 0

        trend.append({
            'label': current.strftime('%b %Y'),
            'income': float(income_value),
            'expense': float(expense_value),
            'net': float(income_value - expense_value),
        })

        if current.month == 12:
            current = date(current.year + 1, 1, 1)
        else:
            current = date(current.year, current.month + 1, 1)

    category_breakdown = db.session.query(
        Category.name,
        Category.color,
        db.func.coalesce(db.func.sum(Transaction.amount), 0).label('total'),
    ).join(Transaction).filter(
        Transaction.is_deleted == False,
        Transaction.type == 'expense',
        Transaction.date >= start_date,
        Transaction.date <= end_date,
    )
    if selected_categories:
        category_breakdown = category_breakdown.filter(Category.id.in_(selected_categories))
    category_breakdown = category_breakdown.group_by(Category.id).order_by(db.desc('total')).all()

    high_spending_months = db.session.query(
        db.func.date_trunc('month', Transaction.date).label('month'),
        db.func.coalesce(db.func.sum(Transaction.amount), 0).label('total')
    ).filter(
        Transaction.is_deleted == False,
        Transaction.type == 'expense',
        Transaction.date >= start_date,
        Transaction.date <= end_date,
    )
    if selected_categories:
        high_spending_months = high_spending_months.filter(Transaction.category_id.in_(selected_categories))
    high_spending_months = high_spending_months.group_by('month').order_by(db.desc('total')).limit(5).all()

    categories = Category.query.order_by(Category.name).all()

    range_income_query = db.session.query(db.func.coalesce(db.func.sum(Transaction.amount), 0)).filter(
        Transaction.is_deleted == False,
        Transaction.type == 'income',
        Transaction.date >= start_date,
        Transaction.date <= end_date,
    )
    range_expense_query = db.session.query(db.func.coalesce(db.func.sum(Transaction.amount), 0)).filter(
        Transaction.is_deleted == False,
        Transaction.type == 'expense',
        Transaction.date >= start_date,
        Transaction.date <= end_date,
    )
    if selected_categories:
        range_income_query = range_income_query.filter(Transaction.category_id.in_(selected_categories))
        range_expense_query = range_expense_query.filter(Transaction.category_id.in_(selected_categories))

    range_income = range_income_query.scalar() or 0
    range_expense = range_expense_query.scalar() or 0
    range_net = float(range_income - range_expense)
    range_rate = round((range_net / float(range_income) * 100), 2) if range_income and range_income != 0 else 0

    top_expenses = category_breakdown[:5]

    forecast = calculate_month_end_forecast(start_date, end_date, selected_categories)

    return render_template(
        'reports/index.html',
        start=start_date.isoformat(),
        end=end_date.isoformat(),
        selected_categories=selected_categories,
        trend=json.dumps({
            'labels': [item['label'] for item in trend],
            'income': [item['income'] for item in trend],
            'expense': [item['expense'] for item in trend],
            'net': [item['net'] for item in trend],
        }),
        breakdown=json.dumps({
            'labels': [item.name for item in category_breakdown],
            'values': [float(item.total) for item in category_breakdown],
            'colors': [item.color for item in category_breakdown],
        }),
        summary={'income': range_income, 'expense': range_expense, 'net': range_net, 'rate': range_rate},
        high_spending_months=high_spending_months,
        forecast=forecast,
        categories=categories,
    )



@reports_bp.route('/data')
def data():
    # Returns filtered trend and breakdown data as JSON
    from datetime import datetime
    start = request.args.get('start')
    end = request.args.get('end')
    raw_cat_ids = request.args.getlist('categories')
    if len(raw_cat_ids) == 1 and raw_cat_ids[0] and ',' in raw_cat_ids[0]:
        cat_items = [x.strip() for x in raw_cat_ids[0].split(',') if x.strip()]
    else:
        cat_items = [x for x in raw_cat_ids if x is not None and x != '']

    # parse dates, fallback to last 12 months
    if start:
        start_date = datetime.fromisoformat(start).date()
    else:
        today = date.today()
        start_date = date(today.year - 1, today.month, 1)
    if end:
        end_date = datetime.fromisoformat(end).date()
    else:
        end_date = date.today()

    cat_ids = [int(x) for x in cat_items if x.strip().isdigit()]

    # build month labels between start_date and end_date
    labels = []
    income_vals = []
    expense_vals = []
    net_vals = []
    cur = date(start_date.year, start_date.month, 1)
    while cur <= end_date:
        labels.append(cur.strftime('%b %Y'))
        # compute month range
        if cur.month == 12:
            m_end = date(cur.year + 1, 1, 1)
        else:
            m_end = date(cur.year, cur.month + 1, 1)

        q = db.session.query(db.func.coalesce(db.func.sum(Transaction.amount), 0))
        q = q.filter(Transaction.is_deleted == False, Transaction.date >= cur, Transaction.date < m_end)
        if cat_ids:
            q = q.filter(Transaction.category_id.in_(cat_ids))
        income = q.filter(Transaction.type == 'income').scalar() or 0
        expense = q.filter(Transaction.type == 'expense').scalar() or 0
        income_vals.append(float(income))
        expense_vals.append(float(expense))
        net_vals.append(float(income - expense))

        # increment month
        if cur.month == 12:
            cur = date(cur.year + 1, 1, 1)
        else:
            cur = date(cur.year, cur.month + 1, 1)

    # breakdown across categories in the selected range
    breakdown_q = db.session.query(
        Category.name,
        Category.color,
        db.func.coalesce(db.func.sum(Transaction.amount), 0).label('total'),
    ).join(Transaction).filter(
        Transaction.is_deleted == False,
        Transaction.type == 'expense', Transaction.date >= start_date, Transaction.date <= end_date,
    )
    if cat_ids:
        breakdown_q = breakdown_q.filter(Category.id.in_(cat_ids))
    breakdown_q = breakdown_q.group_by(Category.id).order_by(db.desc('total')).all()

    breakdown = {
        'labels': [b.name for b in breakdown_q],
        'values': [float(b.total) for b in breakdown_q],
        'colors': [b.color for b in breakdown_q],
    }

    return {
        'trend': {'labels': labels, 'income': income_vals, 'expense': expense_vals, 'net': net_vals},
        'breakdown': breakdown,
    }
