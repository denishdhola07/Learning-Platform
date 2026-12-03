from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, Response
from flask_login import login_required, current_user, logout_user
from models import User, Enrollment, Course, Achievement, Certificate, Review, ChatMessage
import json
from database import db
import os

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')

@profile_bp.route('/')
@login_required
def view_profile():
    enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    courses = [e.course for e in enrollments]
    return render_template('profile.html', user=current_user, enrollments=enrollments, courses=courses)

@profile_bp.route('/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        email = (request.form.get('email') or '').strip().lower()
        if not username or not email:
            flash('Username and email are required', 'danger')
            return redirect(url_for('profile.edit_profile'))
        full_name = request.form.get('full_name')
        bio = request.form.get('bio')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Check if username is already taken
        if username != current_user.username:
            existing = User.query.filter_by(username=username).first()
            if existing:
                flash('Username already taken', 'danger')
                return redirect(url_for('profile.edit_profile'))
        
        # Check if email is already taken
        if email != current_user.email:
            existing = User.query.filter_by(email=email).first()
            if existing:
                flash('Email already taken', 'danger')
                return redirect(url_for('profile.edit_profile'))
        
        # Update profile
        try:
            current_user.username = username
            current_user.email = email
            current_user.full_name = full_name
            current_user.bio = bio
            
            # Update password if provided
            if password:
                if password != confirm_password:
                    db.session.rollback()
                    flash('Passwords do not match', 'danger')
                    return redirect(url_for('profile.edit_profile'))
                if len(password) < 6:
                    db.session.rollback()
                    flash('Password must be at least 6 characters', 'danger')
                    return redirect(url_for('profile.edit_profile'))
                current_user.set_password(password)
            
            db.session.commit()
            flash('Profile updated successfully', 'success')
            return redirect(url_for('profile.view_profile'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating profile', 'danger')
            return redirect(url_for('profile.edit_profile'))
    
    return render_template('edit_profile.html', user=current_user)

SETTING_FIELDS = ['notify_new_courses', 'notify_reminders', 'notify_weekly',
                  'profile_public']


@profile_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        for field in SETTING_FIELDS:
            setattr(current_user, field, request.form.get(field) == 'on')
        db.session.commit()
        flash('Settings saved', 'success')
        return redirect(url_for('profile.settings'))
    return render_template('settings.html', user=current_user)


@profile_bp.route('/export')
@login_required
def export_data():
    """Download all of the current user's data as JSON."""
    u = current_user
    fmt = lambda d: d.isoformat() if d else None
    data = {
        'profile': {'username': u.username, 'email': u.email, 'full_name': u.full_name, 'bio': u.bio,
                    'experience_points': u.experience_points, 'level': u.level, 'joined': fmt(u.created_at)},
        'enrollments': [{'course': e.course.title, 'progress': e.progress, 'completed': e.completed,
                         'enrolled_at': fmt(e.enrolled_at), 'completed_at': fmt(e.completed_at)}
                        for e in Enrollment.query.filter_by(user_id=u.id).all()],
        'achievements': [{'name': a.name, 'earned_at': fmt(a.earned_at)}
                         for a in Achievement.query.filter_by(user_id=u.id).all()],
        'certificates': [{'course': c.course_title, 'code': c.certificate_code, 'issued_at': fmt(c.issued_at)}
                         for c in Certificate.query.filter_by(user_id=u.id).all()],
        'reviews': [{'course_id': r.course_id, 'rating': r.rating, 'comment': r.comment}
                    for r in Review.query.filter_by(user_id=u.id).all()],
        'chat_messages': [{'message': m.message, 'response': m.response, 'at': fmt(m.created_at)}
                          for m in ChatMessage.query.filter_by(user_id=u.id).all()],
    }
    return Response(json.dumps(data, indent=2, ensure_ascii=False), mimetype='application/json',
                    headers={'Content-Disposition': f'attachment; filename={u.username}_data.json'})


@profile_bp.route('/delete', methods=['POST'])
@login_required
def delete_account():
    password = request.form.get('password') or ''
    if not current_user.check_password(password):
        flash('Incorrect password. Account not deleted.', 'danger')
        return redirect(url_for('profile.settings'))
    user = db.session.get(User, current_user.id)
    for e in user.enrollments:
        if e.course and e.course.total_students:
            e.course.total_students -= 1
    logout_user()
    db.session.delete(user)
    db.session.commit()
    flash('Your account has been deleted.', 'info')
    return redirect(url_for('index'))

@profile_bp.route('/my-courses')
@login_required
def my_courses():
    enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    courses = [e.course for e in enrollments]
    
    in_progress = [e for e in enrollments if not e.completed]
    completed = [e for e in enrollments if e.completed]
    
    return render_template('my_courses.html', 
                          in_progress_enrollments=in_progress,
                          completed_enrollments=completed)
