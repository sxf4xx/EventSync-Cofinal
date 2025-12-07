from flask import render_template, flash, redirect, url_for, request, current_app, abort
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug import urls
from app import db
from app.auth import bp
from app.auth.forms import LoginForm, RegistrationForm
from app.models import User, School
from functools import wraps

# Demo user credentials
DEMO_USERS = {
    'admin': {
        'username': 'admin_demo',
        'password': 'admin123',
        'role': 'admin',
        'school_id': 1
    },
    'teacher': {
        'username': 'teacher_demo',
        'password': 'teacher123',
        'role': 'teacher',
        'school_id': 1
    },
    'student': {
        'username': 'student_demo',
        'password': 'student123',
        'role': 'student',
        'school_id': 1
    }
}

def role_required(role):
    """Decorator to require a specific role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                flash(f'You need to be logged in as a {role} to access this page.', 'danger')
                return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('auth.login'))
            
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or urls.url_parse(next_page).netloc != '':
            next_page = url_for('main.index')
        return redirect(next_page)
        
    return render_template('auth/login.html', title='Sign In', form=form)

@bp.route('/demo-login/<role>', methods=['POST'])
def demo_login(role):
    if role not in DEMO_USERS:
        abort(404)
        
    demo_user = DEMO_USERS[role]
    user = User.query.filter_by(username=demo_user['username']).first()
    
    # Create demo user if it doesn't exist
    if user is None:
        user = User(
            username=demo_user['username'],
            role=demo_user['role'],
            school_id=demo_user['school_id']
        )
        # Only set email if the column exists
        if hasattr(User, 'email'):
            user.email = f"{role}@demo.com"
        user.set_password(demo_user['password'])
        db.session.add(user)
        db.session.commit()
    
    login_user(user)
    flash(f'Logged in as demo {role}. Some features may be limited.', 'info')
    return redirect(url_for('main.index'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    
    # Update school choices to include all schools
    form.school.choices = [(s.id, s.name) for s in School.query.order_by('name').all()]
    form.school.choices.insert(0, (0, 'Select School (for teachers)'))
    
    if form.validate_on_submit():
        if form.role.data == 'teacher' and (not form.school.data or form.school.data == 0):
            flash('Please select a school for teacher registration', 'danger')
            return render_template('auth/register.html', title='Register', form=form)
            
        # Create user with email only if it's provided in the form
        user_data = {
            'username': form.username.data,
            'role': form.role.data,
            'school_id': form.school.data if form.role.data == 'teacher' else None
        }
        
        # Only add email if the field exists in the form
        if hasattr(form, 'email') and form.email.data:
            user_data['email'] = form.email.data
            
        user = User(**user_data)
        user.set_password(form.password.data)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Error during registration: {str(e)}')
            flash('An error occurred during registration. The username or email might already be taken.', 'danger')
    
    return render_template('auth/register.html', title='Register', form=form)

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))
