"""
Authentication blueprint - Admin login/logout
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import db, Admin
from app.utils.auth import hash_password, verify_password, login_required, set_admin_session, clear_admin_session

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Username and password are required.', 'error')
            return redirect(url_for('auth.admin_login'))
        
        # Find admin user
        admin = Admin.query.filter_by(username=username).first()
        
        if admin and verify_password(password, admin.password_hash):
            # Login successful
            set_admin_session(admin.id, admin.username)
            flash(f'Welcome, {admin.username}! Trainer workspace ready.', 'success')
            return redirect(url_for('dashboard.admin_dashboard'))
        else:
            flash('Invalid username or password. Please check your trainer credentials and try again.', 'error')
            return redirect(url_for('auth.admin_login'))
    
    return render_template('admin/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def admin_register():
    """Create a new admin account"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if not all([username, email, password, confirm_password]):
            flash('All fields are required.', 'error')
            return redirect(url_for('auth.admin_register'))

        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'error')
            return redirect(url_for('auth.admin_register'))

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return redirect(url_for('auth.admin_register'))

        if password != confirm_password:
            flash('Password and confirm password do not match.', 'error')
            return redirect(url_for('auth.admin_register'))

        existing_username = Admin.query.filter_by(username=username).first()
        if existing_username:
            flash('This username is already taken. Please choose another.', 'error')
            return redirect(url_for('auth.admin_register'))

        existing_email = Admin.query.filter_by(email=email).first()
        if existing_email:
            flash('This email is already registered. Please use another email.', 'error')
            return redirect(url_for('auth.admin_register'))

        try:
            admin = Admin(
                username=username,
                email=email,
                password_hash=hash_password(password)
            )
            db.session.add(admin)
            db.session.commit()
            flash('Admin account created successfully. Please sign in.', 'success')
            return redirect(url_for('auth.admin_login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating account: {str(e)}', 'error')
            return redirect(url_for('auth.admin_register'))

    return render_template('admin/register.html')

@auth_bp.route('/logout', methods=['GET'])
@login_required
def admin_logout():
    """Admin logout"""
    clear_admin_session()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.admin_login'))
