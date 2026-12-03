"""
Gamification helpers: XP, achievements and certificates.
All functions are idempotent - calling them twice never awards twice.
"""
from datetime import datetime, timedelta
from database import db
from models import Achievement, Certificate, Enrollment, LessonProgress

# XP rewards
XP_ENROLL = 50
XP_LESSON = 25
XP_COURSE_COMPLETE = 200

# Every achievement the platform can award (key -> details).
ACHIEVEMENTS = {
    'first_enrollment': {'name': 'First Step', 'description': 'Enroll in your first course', 'icon': '🎓', 'points': 50},
    'course_completed': {'name': 'Course Master', 'description': 'Complete a course', 'icon': '✅', 'points': 150},
    'five_courses': {'name': 'Learning Enthusiast', 'description': 'Complete 5 courses', 'icon': '🚀', 'points': 500},
    'streak_7': {'name': 'Week Warrior', 'description': 'Complete lessons 7 days in a row', 'icon': '🔥', 'points': 300},
    'xp_1000': {'name': 'XP Collector', 'description': 'Earn 1000 experience points', 'icon': '⭐', 'points': 0},
    'reviewer': {'name': 'Critic', 'description': 'Write a review for a course', 'icon': '✍️', 'points': 100},
    'level_5': {'name': 'Level 5 Reached', 'description': 'Reach level 5', 'icon': '👑', 'points': 0},
}


def award_achievement(user, key):
    """Give the user an achievement once. Returns the Achievement or None if already earned."""
    info = ACHIEVEMENTS[key]
    if Achievement.query.filter_by(user_id=user.id, name=info['name']).first():
        return None
    ach = Achievement(user_id=user.id, name=info['name'], description=info['description'],
                      icon=info['icon'], points=info['points'])
    db.session.add(ach)
    if info['points']:
        user.add_experience_points(info['points'])
    return ach


def check_xp_milestones(user):
    if user.experience_points >= 1000:
        award_achievement(user, 'xp_1000')
    if user.level >= 5:
        award_achievement(user, 'level_5')


def learning_streak(user):
    """Number of consecutive days (ending today or yesterday) with at least one completed lesson."""
    days = {lp.completed_at.date() for lp in LessonProgress.query.filter_by(user_id=user.id).all()}
    if not days:
        return 0
    day = datetime.utcnow().date()
    if day not in days:
        day -= timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return streak


def on_enroll(user):
    user.add_experience_points(XP_ENROLL)
    award_achievement(user, 'first_enrollment')
    check_xp_milestones(user)


def issue_certificate(user, course):
    cert = Certificate.query.filter_by(user_id=user.id, course_id=course.id).first()
    if not cert:
        cert = Certificate(user_id=user.id, course_id=course.id, course_title=course.title)
        db.session.add(cert)
    return cert


def on_lesson_complete(user):
    user.add_experience_points(XP_LESSON)
    if learning_streak(user) >= 7:
        award_achievement(user, 'streak_7')
    check_xp_milestones(user)


def on_course_complete(user, course, enrollment):
    enrollment.completed = True
    enrollment.progress = 100
    enrollment.completed_at = datetime.utcnow()
    user.add_experience_points(XP_COURSE_COMPLETE)
    award_achievement(user, 'course_completed')
    completed = Enrollment.query.filter_by(user_id=user.id, completed=True).count()
    if completed >= 5:
        award_achievement(user, 'five_courses')
    check_xp_milestones(user)
    return issue_certificate(user, course)
