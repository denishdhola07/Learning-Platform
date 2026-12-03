from database import db
from models import User, Enrollment, Certificate, Achievement, Lesson, LessonProgress


def lesson_ids(course_id=1):
    return [l.id for l in Lesson.query.filter_by(course_id=course_id).order_by(Lesson.order)]


# ---------- public pages ----------
def test_public_pages(client):
    for url in ['/', '/login', '/signup', '/courses/', '/courses/1', '/advanced/leaderboard',
                '/advanced/course/1/reviews', '/advanced/api/trending', '/advanced/api/search?q=python']:
        assert client.get(url).status_code == 200, url


def test_404(client):
    assert client.get('/courses/999').status_code == 404
    assert client.get('/no-such-page').status_code == 404


def test_course_search(client):
    html = client.get('/courses/?q=SQL').get_data(as_text=True)
    assert 'SQL Basics' in html and 'Python 101' not in html


def test_protected_pages_redirect_to_login(client):
    for url in ['/dashboard/', '/profile/', '/chat/', '/advanced/achievements', '/profile/settings']:
        r = client.get(url)
        assert r.status_code == 302 and '/login' in r.headers['Location'], url


# ---------- auth ----------
def test_signup_validation_and_login(client):
    r = client.post('/signup', data={'username': 'bob', 'email': 'bad', 'password': 'x', 'confirm_password': 'x'})
    assert User.query.filter_by(username='bob').first() is None
    client.post('/signup', data={'username': 'bob', 'email': 'bob@example.com',
                                 'password': 'secret123', 'confirm_password': 'secret123'})
    assert User.query.filter_by(username='bob').first() is not None
    r = client.post('/login', data={'username': 'bob', 'password': 'secret123'})
    assert r.status_code == 302 and '/dashboard' in r.headers['Location']


def test_login_with_email_and_next(client):
    r = client.post('/login?next=/courses/1', data={'username': 'alice@example.com', 'password': 'secret123'})
    assert r.headers['Location'].endswith('/courses/1')


def test_login_blocks_open_redirect(client):
    r = client.post('/login?next=//evil.com', data={'username': 'alice', 'password': 'secret123'})
    assert 'evil.com' not in r.headers['Location']


def test_wrong_password(client):
    r = client.post('/login', data={'username': 'alice', 'password': 'nope'})
    assert r.status_code == 200 and b'Invalid' in r.data


# ---------- learning flow ----------
def test_full_course_flow_awards_certificate(logged_in, app):
    c = logged_in
    c.post('/courses/1/enroll')
    user = User.query.filter_by(username='alice').first()
    assert Enrollment.query.filter_by(user_id=user.id).count() == 1
    assert Achievement.query.filter_by(user_id=user.id, name='First Step').first()

    ids = lesson_ids()
    # completing the same lesson twice must not double progress
    c.post(f'/courses/1/lesson/{ids[0]}/complete')
    data = c.post(f'/courses/1/lesson/{ids[0]}/complete').get_json()
    assert data['already_completed'] and round(data['progress']) == 33

    for lid in ids[1:]:
        data = c.post(f'/courses/1/lesson/{lid}/complete').get_json()
    assert data['course_completed'] and data['progress'] == 100
    cert = Certificate.query.filter_by(user_id=user.id, course_id=1).one()
    assert data['certificate_url'].endswith(cert.certificate_code)
    assert Achievement.query.filter_by(user_id=user.id, name='Course Master').first()
    assert c.get(data['certificate_url']).status_code == 200
    assert cert.certificate_code.encode() in c.get('/advanced/certificates').data


def test_lesson_must_belong_to_course(logged_in):
    logged_in.post('/courses/1/enroll')
    sql_lesson = lesson_ids(2)[0]
    assert logged_in.get(f'/courses/1/lesson/{sql_lesson}').status_code == 404
    assert logged_in.post(f'/courses/1/lesson/{sql_lesson}/complete').status_code == 404


def test_lesson_requires_enrollment(logged_in):
    r = logged_in.post(f'/courses/1/lesson/{lesson_ids()[0]}/complete')
    assert r.status_code == 403


def test_unenroll(logged_in):
    logged_in.post('/courses/1/enroll')
    logged_in.post(f'/courses/1/lesson/{lesson_ids()[0]}/complete')
    logged_in.post('/courses/1/unenroll')
    assert Enrollment.query.count() == 0 and LessonProgress.query.count() == 0


def test_review_requires_enrollment_and_awards_critic(logged_in):
    logged_in.post('/advanced/course/1/review', data={'rating': 5, 'comment': 'x'})
    user = User.query.filter_by(username='alice').first()
    assert not user.reviews
    logged_in.post('/courses/1/enroll')
    logged_in.post('/advanced/course/1/review', data={'rating': 4, 'comment': 'Nice'})
    assert len(user.reviews) == 1
    assert Achievement.query.filter_by(user_id=user.id, name='Critic').first()


def test_logged_in_pages(logged_in):
    logged_in.post('/courses/1/enroll')
    for url in ['/dashboard/', '/profile/', '/profile/edit', '/profile/settings', '/profile/my-courses',
                '/chat/', '/chat/history', '/advanced/achievements', '/advanced/certificates',
                '/advanced/recommendations', '/advanced/api/stats', f'/courses/1/lesson/{lesson_ids()[0]}']:
        assert logged_in.get(url).status_code == 200, url


# ---------- chat ----------
def test_chat(logged_in):
    data = logged_in.post('/chat/send', json={'message': 'Tell me about python'}).get_json()
    assert data['success'] and data['ai_response']
    assert len(logged_in.get('/chat/history').get_json()['messages']) == 1
    logged_in.post('/chat/clear')
    assert logged_in.get('/chat/history').get_json()['messages'] == []
    assert logged_in.post('/chat/send', json={'message': ''}).status_code == 400


# ---------- profile / settings ----------
def test_settings_export_and_delete(logged_in):
    logged_in.post('/profile/settings', data={'notify_weekly': 'on'})
    user = User.query.filter_by(username='alice').first()
    assert user.notify_weekly and not user.notify_new_courses and not user.profile_public

    r = logged_in.get('/profile/export')
    assert r.status_code == 200 and r.get_json()['profile']['username'] == 'alice'

    logged_in.post('/profile/delete', data={'password': 'wrong'})
    assert User.query.filter_by(username='alice').first() is not None
    logged_in.post('/profile/delete', data={'password': 'secret123'})
    assert User.query.filter_by(username='alice').first() is None


def test_edit_profile(logged_in):
    logged_in.post('/profile/edit', data={'username': 'alice', 'email': 'alice@example.com',
                                          'full_name': 'Alice A', 'bio': 'hi', 'password': '', 'confirm_password': ''})
    assert User.query.filter_by(username='alice').first().full_name == 'Alice A'


# ---------- security ----------
def test_csrf_enforced_when_enabled(app, client):
    app.config['WTF_CSRF_ENABLED'] = True
    try:
        r = client.post('/login', data={'username': 'alice', 'password': 'secret123'})
        assert r.status_code == 400
    finally:
        app.config['WTF_CSRF_ENABLED'] = False
