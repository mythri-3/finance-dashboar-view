from datetime import date, datetime
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db
from models.transaction import Transaction, TransactionAudit
from models.category import Category

transactions_bp = Blueprint('transactions', __name__, url_prefix='/transactions')


@transactions_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    filter_type = request.args.get('type', 'all')
    month = request.args.get('month', None, type=int)
    year = request.args.get('year', None, type=int)
    category_id = request.args.get('category_id', None, type=int)

    query = Transaction.query.join(Category).filter(Transaction.is_deleted == False)
    if filter_type in ('income', 'expense'):
        query = query.filter(Transaction.type == filter_type)
    if month and year:
        query = query.filter(db.extract('month', Transaction.date) == month, db.extract('year', Transaction.date) == year)
    if category_id:
        query = query.filter(Transaction.category_id == category_id)

    pagination = query.order_by(Transaction.date.desc()).paginate(page=page, per_page=20, error_out=False)
    categories = Category.query.order_by(Category.name).all()

    income_total = query.filter(Transaction.type == 'income').with_entities(db.func.coalesce(db.func.sum(Transaction.amount), 0)).scalar() or 0
    expense_total = query.filter(Transaction.type == 'expense').with_entities(db.func.coalesce(db.func.sum(Transaction.amount), 0)).scalar() or 0
    net_total = income_total - expense_total

    return render_template(
        'transactions/index.html',
        transactions=pagination.items,
        pagination=pagination,
        categories=categories,
        filter_type=filter_type,
        selected_month=month,
        selected_year=year,
        selected_category_id=category_id,
        summary={'income': income_total, 'expense': expense_total, 'net': net_total},
    )


@transactions_bp.route('/add', methods=['GET', 'POST'])
def add():
    categories = Category.query.order_by(Category.type, Category.name).all()
    if request.method == 'POST':
        amount = request.form.get('amount', '').strip()
        tx_type = request.form.get('type', 'expense')
        category_id = request.form.get('category_id', type=int)
        description = request.form.get('description', '').strip()
        date_value = request.form.get('date')

        try:
            amount_val = Decimal(amount)
        except Exception:
            amount_val = Decimal('0')

        if not amount or amount_val <= 0:
            flash('Please enter a positive amount.', 'error')
            return redirect(url_for('transactions.add'))
        category = Category.query.get(category_id)
        if category is None or category.type != tx_type:
            flash('Select a valid category for the chosen transaction type.', 'error')
            return redirect(url_for('transactions.add'))

        transaction = Transaction(
            amount=amount_val,
            type=tx_type,
            category_id=category_id,
            description=description,
            date=date.fromisoformat(date_value) if date_value else date.today(),
        )
        db.session.add(transaction)
        db.session.commit()
        flash('Transaction created successfully.', 'success')
        return redirect(url_for('transactions.index'))

    return render_template('transactions/add.html', categories=categories, default_date=date.today().isoformat())


@transactions_bp.route('/<int:transaction_id>/edit', methods=['GET', 'POST'])
def edit(transaction_id):
    transaction = Transaction.query.filter_by(id=transaction_id, is_deleted=False).first_or_404()
    categories = Category.query.order_by(Category.type, Category.name).all()
    if request.method == 'POST':
        amount = request.form.get('amount', '').strip()
        tx_type = request.form.get('type', 'expense')
        category_id = request.form.get('category_id', type=int)
        description = request.form.get('description', '').strip()
        date_value = request.form.get('date')

        try:
            amount_val = Decimal(amount)
        except Exception:
            amount_val = Decimal('0')

        if not amount or amount_val <= 0:
            flash('Please enter a positive amount.', 'error')
            return redirect(url_for('transactions.edit', transaction_id=transaction_id))
        category = Category.query.get(category_id)
        if category is None or category.type != tx_type:
            flash('Select a valid category for the chosen transaction type.', 'error')
            return redirect(url_for('transactions.edit', transaction_id=transaction_id))

        original_values = {
            'amount': str(transaction.amount),
            'type': transaction.type,
            'category_id': transaction.category_id,
            'description': transaction.description,
            'date': transaction.date.isoformat(),
        }

        transaction.amount = amount_val
        transaction.type = tx_type
        transaction.category_id = category_id
        transaction.description = description
        transaction.date = date.fromisoformat(date_value) if date_value else transaction.date

        updated_values = {
            'amount': str(transaction.amount),
            'type': transaction.type,
            'category_id': transaction.category_id,
            'description': transaction.description,
            'date': transaction.date.isoformat(),
        }

        changes = {
            field: {'old': original_values[field], 'new': updated_values[field]}
            for field in original_values
            if original_values[field] != updated_values[field]
        }

        if changes:
            audit = TransactionAudit(transaction_id=transaction.id, action='updated', changes=changes)
            db.session.add(audit)

        db.session.commit()
        flash('Transaction updated successfully.', 'success')
        return redirect(url_for('transactions.index'))

    return render_template('transactions/edit.html', transaction=transaction, categories=categories)


@transactions_bp.route('/<int:transaction_id>/delete', methods=['POST'])
def delete(transaction_id):
    transaction = Transaction.query.filter_by(id=transaction_id, is_deleted=False).first_or_404()
    delete_reason = request.form.get('delete_reason', '').strip()
    if not delete_reason:
        flash('Please provide a reason for deleting the transaction.', 'error')
        return redirect(url_for('transactions.edit', transaction_id=transaction_id))

    transaction.is_deleted = True
    transaction.deleted_at = datetime.utcnow()
    transaction.delete_reason = delete_reason
    audit = TransactionAudit(transaction_id=transaction.id, action='deleted', reason=delete_reason)
    db.session.add(audit)
    db.session.commit()
    flash('Transaction deleted successfully.', 'success')
    return redirect(url_for('transactions.index'))


@transactions_bp.route('/<int:transaction_id>/restore', methods=['POST'])
def restore(transaction_id):
    transaction = Transaction.query.filter_by(id=transaction_id, is_deleted=True).first_or_404()
    transaction.is_deleted = False
    transaction.deleted_at = None
    transaction.delete_reason = None
    audit = TransactionAudit(transaction_id=transaction.id, action='restored')
    db.session.add(audit)
    db.session.commit()
    flash('Transaction restored successfully.', 'success')
    return redirect(url_for('transactions.history'))


@transactions_bp.route('/history')
def history():
    active_tab = request.args.get('tab', 'deleted')
    deleted_transactions = Transaction.query.filter_by(is_deleted=True).order_by(Transaction.deleted_at.desc()).all()
    updated_history = TransactionAudit.query.filter_by(action='updated').order_by(TransactionAudit.created_at.desc()).all()
    return render_template(
        'transactions/history.html',
        active_tab=active_tab,
        deleted_transactions=deleted_transactions,
        updated_history=updated_history,
    )
