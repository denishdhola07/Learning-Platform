from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_login import login_required, current_user
from models import Course, Enrollment, Lesson, LessonProgress, Certificate
from database import db
import gamification

courses_bp = Blueprint('courses', __name__, url_prefix='/courses')


def _completed_lesson_ids(user_id, course_id):
    rows = LessonProgress.query.filter_by(user_id=user_id, course_id=course_id).all()
    return {r.lesson_id for r in rows}


@courses_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category') or None
    q = (request.args.get('q') or '').strip()

    query = Course.query
    if category:
        query = query.filter_by(category=category)
    if q:
        like = f'%{q}%'
        query = query.filter((Course.title.ilike(like)) | (Course.description.ilike(like)) |
                             (Course.instructor.ilike(like)))

    courses = query.order_by(Course.id).paginate(page=page, per_page=12, error_out=False)
    categories = db.session.query(Course.category).distinct().filter(Course.category != None).all()
    categories = [c[0] for c in categories]

    return render_template('courses.html', courses=courses, categories=categories,
                           selected_category=category, q=q)


@courses_bp.route('/<int:course_id>')
def view_course(course_id):
    course = Course.query.get_or_404(course_id)
    lessons = Lesson.query.filter_by(course_id=course_id).order_by(Lesson.order).all()

    enrolled = False
    enrollment = None
    completed_ids = set()
    certificate = None
    next_lesson = lessons[0] if lessons else None
    if current_user.is_authenticated:
        enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
        if enrollment:
            enrolled = True
            completed_ids = _completed_lesson_ids(current_user.id, course_id)
            next_lesson = next((l for l in lessons if l.id not in completed_ids), next_lesson)
            certificate = Certificate.query.filter_by(user_id=current_user.id, course_id=course_id).first()

    return render_template('course_detail.html', course=course, lessons=lessons, enrolled=enrolled,
                           enrollment=enrollment, completed_ids=completed_ids,
                           next_lesson=next_lesson, certificate=certificate)


@courses_bp.route('/<int:course_id>/enroll', methods=['POST'])
@login_required
def enroll(course_id):
    course = Course.query.get_or_404(course_id)

    existing = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if existing:
        flash('You are already enrolled in this course', 'warning')
        return redirect(url_for('courses.view_course', course_id=course_id))

    enrollment = Enrollment(user_id=current_user.id, course_id=course_id)
    try:
        db.session.add(enrollment)
        course.total_students = (course.total_students or 0) + 1
        gamification.on_enroll(current_user)
        db.session.commit()
        flash(f'Successfully enrolled in {course.title}! (+{gamification.XP_ENROLL} XP)', 'success')
    except Exception:
        db.session.rollback()
        flash('An error occurred while enrolling', 'danger')

    return redirect(url_for('courses.view_course', course_id=course_id))


@courses_bp.route('/<int:course_id>/unenroll', methods=['POST'])
@login_required
def unenroll(course_id):
    course = Course.query.get_or_404(course_id)
    enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if not enrollment:
        flash('You are not enrolled in this course', 'warning')
        return redirect(url_for('courses.view_course', course_id=course_id))
    LessonProgress.query.filter_by(user_id=current_user.id, course_id=course_id).delete()
    db.session.delete(enrollment)
    course.total_students = max(0, (course.total_students or 1) - 1)
    db.session.commit()
    flash(f'You have left {course.title}', 'info')
    return redirect(url_for('profile.my_courses'))


@courses_bp.route('/<int:course_id>/lesson/<int:lesson_id>')
@login_required
def view_lesson(course_id, lesson_id):
    course = Course.query.get_or_404(course_id)
    lesson = Lesson.query.get_or_404(lesson_id)
    if lesson.course_id != course.id:
        abort(404)

    enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if not enrollment:
        flash('You must be enrolled in this course to view lessons', 'warning')
        return redirect(url_for('courses.view_course', course_id=course_id))

    lessons = Lesson.query.filter_by(course_id=course_id).order_by(Lesson.order).all()
    idx = next((i for i, l in enumerate(lessons) if l.id == lesson.id), 0)
    prev_lesson = lessons[idx - 1] if idx > 0 else None
    next_lesson = lessons[idx + 1] if idx + 1 < len(lessons) else None
    completed_ids = _completed_lesson_ids(current_user.id, course_id)

    return render_template('lesson.html', course=course, lesson=lesson, lessons=lessons,
                           enrollment=enrollment, completed_ids=completed_ids,
                           prev_lesson=prev_lesson, next_lesson=next_lesson)


@courses_bp.route('/<int:course_id>/lesson/<int:lesson_id>/complete', methods=['POST'])
@login_required
def complete_lesson(course_id, lesson_id):
    course = Course.query.get_or_404(course_id)
    lesson = Lesson.query.get_or_404(lesson_id)
    if lesson.course_id != course.id:
        return jsonify({'success': False, 'message': 'Lesson not in this course'}), 404

    enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if not enrollment:
        return jsonify({'success': False, 'message': 'Not enrolled'}), 403

    already = LessonProgress.query.filter_by(user_id=current_user.id, lesson_id=lesson_id).first()
    certificate = None
    try:
        if not already:
            db.session.add(LessonProgress(user_id=current_user.id, lesson_id=lesson_id, course_id=course_id))
            db.session.flush()
            gamification.on_lesson_complete(current_user)

        total = Lesson.query.filter_by(course_id=course_id).count()
        done = LessonProgress.query.filter_by(user_id=current_user.id, course_id=course_id).count()
        enrollment.progress = round(done / total * 100, 2) if total else 0

        if total and done >= total and not enrollment.completed:
            certificate = gamification.on_course_complete(current_user, course, enrollment)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Could not save progress'}), 500

    return jsonify({
        'success': True,
        'already_completed': bool(already),
        'progress': enrollment.progress,
        'course_completed': enrollment.completed,
        'certificate_url': url_for('advanced.view_certificate', code=certificate.certificate_code) if certificate else None,
        'xp': current_user.experience_points,
        'level': current_user.level,
    })
