from flask import render_template, flash, redirect, url_for, request, abort
from flask_login import login_required, current_user
from app import db
from app.main import bp
from app.models import User, Event, School
from datetime import datetime
from app.main.forms import EventForm, TeacherProfileForm
from functools import wraps

def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'teacher':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def school_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.school_id:
            flash('You must be associated with a school to perform this action.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/')
@bp.route('/dashboard')
@login_required
def index():
    # Get the selected school or default to the user's school
    school_id = request.args.get('school_id', type=int) or (current_user.school_id if current_user.role == 'teacher' else None)
    section = request.args.get('section', 'home')
    
    # Get all schools for the dropdown
    all_schools = School.query.order_by('name').all()
    
    # Get events based on filters
    events_query = Event.query
    if school_id:
        events_query = events_query.filter_by(school_id=school_id)
    
    # Get the selected school info
    selected_school = School.query.get(school_id) if school_id else None
    
    # Get upcoming events (next 30 days)
    upcoming_events = events_query.filter(Event.date >= datetime.utcnow())\
                                .order_by(Event.date.asc())\
                                .limit(5).all()
    
    # Prepare template data
    template_data = {
        'title': 'Dashboard',
        'section': section,
        'all_schools': all_schools,
        'selected_school': selected_school,
        'upcoming_events': upcoming_events,
        'selected_school_id': school_id,
        'is_teacher': current_user.role == 'teacher'
    }
    
    # Add section-specific data
    if section == 'events':
        events = events_query.order_by(Event.date.desc()).all()
        template_data.update({'events': events})
    elif section == 'calendar':
        # Get all events for the calendar
        calendar_events = events_query.all()
        template_data.update({'calendar_events': calendar_events})
    
    return render_template('main/dashboard.html', **template_data)

@bp.route('/event/new', methods=['GET', 'POST'])
@login_required
@teacher_required
def create_event():
    # Get the school_id from the form or default to the teacher's school
    school_id = request.form.get('school_id', current_user.school_id)
    
    # If no school_id is provided, redirect back with an error
    if not school_id:
        flash('Please select a school', 'danger')
        return redirect(url_for('main.index'))
    
    # Verify the teacher has permission to create events for this school
    if school_id != current_user.school_id and not current_user.is_admin():
        flash('You can only create events for your own school', 'danger')
        return redirect(url_for('main.index'))
    
    form = EventForm()
    form.school_id.data = current_user.school_id  # Pre-fill the school ID
    
    if form.validate_on_submit():
        try:
            event = Event(
                title=form.title.data,
                description=form.description.data,
                date=datetime.combine(form.date.data, form.time.data),
                school_id=current_user.school_id,
                creator_id=current_user.id
            )
            db.session.add(event)
            db.session.commit()
            flash('Event created successfully!', 'success')
            return redirect(url_for('main.index'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while creating the event. Please try again.', 'danger')
    
    return render_template('main/create_event.html', title='Create Event', form=form)

@bp.route('/event/<int:event_id>')
@login_required
def view_event(event_id):
    event = Event.query.get_or_404(event_id)
    can_edit = current_user.role == 'teacher' and event.school_id == current_user.school_id
    return render_template('main/event.html', event=event, can_edit=can_edit)

@bp.route('/event/<int:event_id>/edit', methods=['GET', 'POST'])
@login_required
@teacher_required
@school_required
def edit_event(event_id):
    event = Event.query.get_or_404(event_id)
    
    # Ensure the event belongs to the teacher's school
    if event.school_id != current_user.school_id:
        flash('You can only edit events from your school.', 'danger')
        return redirect(url_for('main.index'))
    
    form = EventForm()
    if form.validate_on_submit():
        event.title = form.title.data
        event.description = form.description.data
        event.date = datetime.combine(form.date.data, form.time.data)
        db.session.commit()
        flash('Event updated successfully!', 'success')
        return redirect(url_for('main.view_event', event_id=event.id))
    elif request.method == 'GET':
        form.title.data = event.title
        form.description.data = event.description
        form.date.data = event.date.date()
        form.time.data = event.date.time()
    return render_template('main/edit_event.html', title='Edit Event', form=form, event=event)

@bp.route('/event/<int:event_id>/delete', methods=['POST'])
@login_required
@teacher_required
@school_required
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    
    # Ensure the event belongs to the teacher's school
    if event.school_id != current_user.school_id:
        flash('You can only delete events from your school.', 'danger')
        return redirect(url_for('main.index'))
    
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted successfully!', 'success')
    return redirect(url_for('main.index'))

@bp.route('/teacher/settings', methods=['GET', 'POST'])
@login_required
@teacher_required
def teacher_settings():
    form = TeacherProfileForm()
    
    if form.validate_on_submit():
        # Update teacher's profile information
        current_user.contact_phone = form.contact_phone.data
        current_user.bio = form.bio.data
        current_user.office_hours = form.office_hours.data
        current_user.website_url = form.website_url.data
        current_user.calendar_embed_code = form.calendar_embed_code.data
        
        db.session.commit()
        flash('Your profile has been updated!', 'success')
        return redirect(url_for('main.teacher_settings'))
    elif request.method == 'GET':
        # Pre-populate form with current user data
        form.contact_phone.data = current_user.contact_phone
        form.bio.data = current_user.bio
        form.office_hours.data = current_user.office_hours
        form.website_url.data = current_user.website_url
        form.calendar_embed_code.data = current_user.calendar_embed_code
    
    return render_template('main/teacher_settings.html', title='Teacher Settings', form=form)

@bp.route('/teacher/upload_avatar', methods=['POST'])
@login_required
@teacher_required
def upload_avatar():
    if 'avatar' not in request.files:
        return {'success': False, 'message': 'No file uploaded'}, 400
    
    file = request.files['avatar']
    if file.filename == '':
        return {'success': False, 'message': 'No file selected'}, 400
    
    if file:
        # Save the file to the uploads folder
        filename = f"avatar_{current_user.id}_{int(datetime.utcnow().timestamp())}.{file.filename.rsplit('.', 1)[1].lower()}"
        filepath = os.path.join('app', 'static', 'uploads', 'avatars', filename)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save the file
        file.save(filepath)
        
        # Update user's avatar path (relative to static folder)
        current_user.avatar = f"uploads/avatars/{filename}"
        db.session.commit()
        
        return {
            'success': True, 
            'filePath': url_for('static', filename=f'uploads/avatars/{filename}')
        }
    
    return {'success': False, 'message': 'Error uploading file'}, 500

# Subscription functionality has been removed - students now see all schools
