from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db
from models.user import User

auth_bp = Blueprint('auth', __name__)


def current_user():
    if session.get('user_id'):
        return User.query.get(session['user_id'])
    return None


def refresh_session(user):
    session['user_id'] = user.id
    session['username'] = user.username


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('user_id'):
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not username or not email or not password or not confirm_password:
            flash('Please complete all fields.', 'error')
            return redirect(url_for('auth.register'))

        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('auth.register'))

        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash('Username or email already exists. Use a different one.', 'error')
            return redirect(url_for('auth.register'))

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
        )
        db.session.add(user)
        db.session.commit()

        session['user_id'] = user.id
        session['username'] = user.username
        flash('Registration successful. You are now logged in.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('user_id'):
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter((User.username == username) | (User.email == username)).first()
        if user is None or not check_password_hash(user.password_hash, password):
            flash('Invalid username/email or password.', 'error')
            return redirect(url_for('auth.login'))

        session['user_id'] = user.id
        session['username'] = user.username
        flash('Login successful.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('auth/login.html')


@auth_bp.route('/settings', methods=['GET', 'POST'])
def settings():
    user = current_user()
    if user is None:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not username:
            flash('Username cannot be empty.', 'error')
            return redirect(url_for('auth.settings'))

        if username != user.username and User.query.filter_by(username=username).first():
            flash('Username is already taken.', 'error')
            return redirect(url_for('auth.settings'))

        if current_password:
            if not check_password_hash(user.password_hash, current_password):
                flash('Current password is incorrect.', 'error')
                return redirect(url_for('auth.settings'))

            if not new_password:
                flash('Enter a new password to update it.', 'error')
                return redirect(url_for('auth.settings'))

            if new_password != confirm_password:
                flash('New passwords do not match.', 'error')
                return redirect(url_for('auth.settings'))

            user.password_hash = generate_password_hash(new_password)

        user.username = username
        db.session.commit()
        refresh_session(user)
        flash('Settings updated successfully.', 'success')
        return redirect(url_for('auth.settings'))

    return render_template('auth/settings.html', user=user)


@auth_bp.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))
