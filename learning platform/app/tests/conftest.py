import os
import sys

import pytest

# Make the app package importable and use the in-memory testing config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ['FLASK_ENV'] = 'testing'

from app import app as flask_app  # noqa: E402
from database import db  # noqa: E402
from models import User, Course, Lesson  # noqa: E402


@pytest.fixture
def app():
    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        course = Course(title='Python 101', description='Learn Python', category='Programming',
                        level='Beginner', price=0, rating=4.8, is_trending=True)
        other = Course(title='SQL Basics', description='Learn SQL', category='Programming',
                       level='Beginner', price=0, rating=4.5)
        db.session.add_all([course, other])
        db.session.flush()
        for i in range(1, 4):
            db.session.add(Lesson(course_id=course.id, title=f'Lesson {i}', order=i, content=f'Content {i}'))
        db.session.add(Lesson(course_id=other.id, title='SQL intro', order=1))
        user = User(username='alice', email='alice@example.com')
        user.set_password('secret123')
        db.session.add(user)
        db.session.commit()
        yield flask_app
        db.session.remove()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def logged_in(client):
    client.post('/login', data={'username': 'alice', 'password': 'secret123'})
    return client
