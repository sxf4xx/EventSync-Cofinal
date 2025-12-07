from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.admin import bp
from app.models import School
from app.admin.forms import SchoolForm

@bp.before_request
@login_required
def admin_required():
    if not current_user.is_authenticated or not current_user.is_admin():
        return redirect(url_for('main.index'))

@bp.route('/admin/schools')
@login_required
def manage_schools():
    schools = School.query.order_by(School.name).all()
    return render_template('admin/schools.html', title='Manage Schools', schools=schools)

@bp.route('/admin/school/add', methods=['GET', 'POST'])
@login_required
def add_school():
    form = SchoolForm()
    if form.validate_on_submit():
        school = School(
            name=form.name.data,
            location=form.location.data
        )
        db.session.add(school)
        db.session.commit()
        flash(f'Successfully added {school.name} to schools.', 'success')
        return redirect(url_for('admin.manage_schools'))
    return render_template('admin/add_school.html', title='Add School', form=form)

@bp.route('/admin/school/<int:school_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_school(school_id):
    school = School.query.get_or_404(school_id)
    form = SchoolForm(obj=school)
    if form.validate_on_submit():
        school.name = form.name.data
        school.location = form.location.data
        db.session.commit()
        flash(f'Successfully updated {school.name}.', 'success')
        return redirect(url_for('admin.manage_schools'))
    return render_template('admin/edit_school.html', title='Edit School', form=form, school=school)

@bp.route('/admin/school/<int:school_id>/delete', methods=['POST'])
@login_required
def delete_school(school_id):
    school = School.query.get_or_404(school_id)
    school_name = school.name
    db.session.delete(school)
    db.session.commit()
    flash(f'Successfully deleted {school_name}.', 'success')
    return redirect(url_for('admin.manage_schools'))
