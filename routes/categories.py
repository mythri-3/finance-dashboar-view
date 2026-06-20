from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import and_
from models import db
from models.category import Category
from models.transaction import Transaction

categories_bp = Blueprint('categories', __name__, url_prefix='/categories')


@categories_bp.route('/')
def index():
    results = db.session.query(
        Category,
        db.func.count(Transaction.id).label('transaction_count'),
        db.func.coalesce(db.func.sum(Transaction.amount), 0).label('total_amount'),
    ).outerjoin(Transaction, and_(Transaction.category_id == Category.id, Transaction.is_deleted == False)).group_by(Category.id).order_by(Category.type, Category.name).all()

    return render_template('categories/index.html', categories=results)


@categories_bp.route('/add', methods=['POST'])
def add():
    name = request.form.get('name', '').strip()
    category_type = request.form.get('type', '').strip()
    color = request.form.get('color', '').strip()
    icon = request.form.get('icon', '').strip() or 'tag'

    if not name or category_type not in ('income', 'expense') or not color:
        flash('Please provide a valid name, type, and color.', 'error')
        return redirect(url_for('categories.index'))

    if Category.query.filter_by(name=name).first():
        flash('A category with that name already exists.', 'error')
        return redirect(url_for('categories.index'))

    category = Category(name=name, type=category_type, color=color, icon=icon)
    db.session.add(category)
    db.session.commit()
    flash('Category added successfully.', 'success')
    return redirect(url_for('categories.index'))


@categories_bp.route('/<int:category_id>/delete', methods=['POST'])
def delete(category_id):
    category = Category.query.get_or_404(category_id)
    if category.transactions.count() > 0:
        flash('Cannot delete a category that has transactions.', 'error')
        return redirect(url_for('categories.index'))

    db.session.delete(category)
    db.session.commit()
    flash('Category removed.', 'success')
    return redirect(url_for('categories.index'))
