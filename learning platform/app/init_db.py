"""
Initialize database with sample data
Run this script to populate the database with demo courses and users
"""

from app import app
from database import db
from models import User, Course, Lesson, Enrollment, LessonProgress, Review
import gamification

def init_database():
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        # Create demo users
        print("Creating demo users...")
        user1 = User(
            username='demo',
            email='demo@example.com',
            full_name='Demo User',
            bio='A passionate learner exploring AI and programming'
        )
        user1.set_password('demo123')
        
        user2 = User(
            username='john',
            email='john@example.com',
            full_name='John Doe',
            bio='Learning web development and Python'
        )
        user2.set_password('password123')
        
        db.session.add(user1)
        db.session.add(user2)
        db.session.commit()
        print("✓ Demo users created")
        
        # Create courses
        print("Creating courses...")
        courses_data = [
            {
                'title': 'Python Fundamentals',
                'description': 'Learn Python programming from scratch. Master variables, loops, functions, and object-oriented programming.',
                'category': 'Programming',
                'level': 'Beginner',
                'duration': '4 weeks',
                'instructor': 'Dr. Sarah Chen',
                'price': 49.99,
                'rating': 4.8,
                'total_students': 1250
            },
            {
                'title': 'JavaScript for Web Development',
                'description': 'Complete JavaScript course covering ES6, DOM manipulation, AJAX, and modern frameworks.',
                'category': 'Programming',
                'level': 'Intermediate',
                'duration': '6 weeks',
                'instructor': 'Mike Johnson',
                'price': 59.99,
                'rating': 4.7,
                'total_students': 890
            },
            {
                'title': 'React.js Mastery',
                'description': 'Build modern web applications with React. Learn hooks, state management, and best practices.',
                'category': 'Web Development',
                'level': 'Intermediate',
                'duration': '8 weeks',
                'instructor': 'Emma Wilson',
                'price': 69.99,
                'rating': 4.9,
                'total_students': 756
            },
            {
                'title': 'Machine Learning Basics',
                'description': 'Introduction to machine learning with Python. Learn supervised learning, unsupervised learning, and neural networks.',
                'category': 'AI & ML',
                'level': 'Intermediate',
                'duration': '10 weeks',
                'instructor': 'Prof. Rajesh Kumar',
                'price': 79.99,
                'rating': 4.6,
                'total_students': 543
            },
            {
                'title': 'SQL for Data Analysis',
                'description': 'Master SQL for data analysis. Learn to query, aggregate, and manipulate data effectively.',
                'category': 'Programming',
                'level': 'Beginner',
                'duration': '3 weeks',
                'instructor': 'Lisa Anderson',
                'price': 39.99,
                'rating': 4.5,
                'total_students': 1100
            },
            {
                'title': 'Full Stack Web Development',
                'description': 'Complete full stack course: Frontend (HTML, CSS, JS, React), Backend (Node.js, Express), and Database (MongoDB).',
                'category': 'Web Development',
                'level': 'Advanced',
                'duration': '12 weeks',
                'instructor': 'Tom Brown',
                'price': 99.99,
                'rating': 4.8,
                'total_students': 432
            },
            {
                'title': 'Deep Learning with TensorFlow',
                'description': 'Advanced deep learning course using TensorFlow and Keras. Build neural networks for image and text processing.',
                'category': 'AI & ML',
                'level': 'Advanced',
                'duration': '12 weeks',
                'instructor': 'Dr. Alex Rodriguez',
                'price': 89.99,
                'rating': 4.7,
                'total_students': 234
            },
            {
                'title': 'HTML & CSS Fundamentals',
                'description': 'Learn the basics of web design. Master HTML structure, CSS styling, and responsive design principles.',
                'category': 'Web Development',
                'level': 'Beginner',
                'duration': '2 weeks',
                'instructor': 'Claire Martinez',
                'price': 29.99,
                'rating': 4.9,
                'total_students': 2100
            },
            {
                'title': 'Data Science with Pandas',
                'description': 'Learn data manipulation and analysis using Pandas. Clean, explore, and visualize data like a pro.',
                'category': 'Programming',
                'level': 'Intermediate',
                'duration': '6 weeks',
                'instructor': 'Dr. Priya Singh',
                'price': 69.99,
                'rating': 4.6,
                'total_students': 678
            },
            {
                'title': 'Natural Language Processing',
                'description': 'Introduction to NLP. Learn text processing, sentiment analysis, and language models.',
                'category': 'AI & ML',
                'level': 'Advanced',
                'duration': '8 weeks',
                'instructor': 'Dr. James Thompson',
                'price': 84.99,
                'rating': 4.8,
                'total_students': 312
            }
        ]
        
        courses = []
        for data in courses_data:
            course = Course(**data)
            courses.append(course)
            db.session.add(course)
        
        db.session.commit()
        print(f"✓ {len(courses)} courses created")
        
        # Create lessons for first course
        print("Creating course lessons...")
        lessons_data = [
            {'course_id': 1, 'title': 'Introduction to Python', 'order': 1, 
             'content': 'Learn about Python and its applications in modern development. Understand why Python is so popular for beginners and professionals alike.'},
            {'course_id': 1, 'title': 'Variables and Data Types', 'order': 2,
             'content': 'Master Python variables, strings, numbers, and lists. Understand how to store and manipulate data.'},
            {'course_id': 1, 'title': 'Control Flow', 'order': 3,
             'content': 'Learn if-else statements, loops, and how to control program flow.'},
            {'course_id': 1, 'title': 'Functions', 'order': 4,
             'content': 'Create reusable code with functions. Learn parameters, return values, and best practices.'},
            
            {'course_id': 2, 'title': 'JavaScript Basics', 'order': 1,
             'content': 'Introduction to JavaScript. Learn syntax, variables, and how to interact with HTML.'},
            {'course_id': 2, 'title': 'DOM Manipulation', 'order': 2,
             'content': 'Learn to manipulate the Document Object Model. Change HTML and CSS dynamically.'},
            {'course_id': 2, 'title': 'Async and Promises', 'order': 3,
             'content': 'Master asynchronous programming with callbacks, promises, and async/await.'},
        ]
        
        # Every other course gets a generic 4-part curriculum so it can be completed
        generic = [
            ('Introduction & Setup', 'Course overview, learning goals and setting up your environment.'),
            ('Core Concepts', 'The fundamental ideas of {t}, explained with simple examples.'),
            ('Hands-on Project', 'Apply what you learned by building a small project step by step.'),
            ('Review & Next Steps', 'Recap the key points of {t} and plan where to go next.'),
        ]
        with_lessons = {d['course_id'] for d in lessons_data}
        for course in courses:
            if course.id not in with_lessons:
                for n, (title, content) in enumerate(generic, start=1):
                    lessons_data.append({'course_id': course.id, 'title': title, 'order': n,
                                         'content': content.format(t=course.title)})

        # Mark a few courses as featured / trending (used by recommendations & trending API)
        for course in courses:
            course.is_trending = course.rating >= 4.7
            course.is_featured = course.id in (1, 3, 4)

        for data in lessons_data:
            lesson = Lesson(**data)
            db.session.add(lesson)
        
        db.session.commit()
        print(f"✓ {len(lessons_data)} lessons created")
        
        # Create enrollments with real lesson progress
        print("Creating enrollments and progress...")

        def enroll_with_progress(user, course, lessons_done):
            enrollment = Enrollment(user_id=user.id, course_id=course.id)
            db.session.add(enrollment)
            course.total_students = (course.total_students or 0) + 1
            gamification.on_enroll(user)
            lessons = Lesson.query.filter_by(course_id=course.id).order_by(Lesson.order).all()
            for lesson in lessons[:lessons_done]:
                db.session.add(LessonProgress(user_id=user.id, lesson_id=lesson.id, course_id=course.id))
                gamification.on_lesson_complete(user)
            db.session.flush()
            enrollment.progress = round(min(lessons_done, len(lessons)) / len(lessons) * 100, 2)
            if lessons_done >= len(lessons):
                gamification.on_course_complete(user, course, enrollment)

        enroll_with_progress(user1, courses[0], 2)   # demo: Python 50%
        enroll_with_progress(user1, courses[1], 3)   # demo: JavaScript completed -> certificate
        enroll_with_progress(user2, courses[0], 1)   # john: Python 25%
        db.session.add(Review(user_id=user1.id, course_id=courses[1].id, rating=5,
                              comment='Clear explanations and great examples!'))
        gamification.award_achievement(user1, 'reviewer')
        db.session.commit()
        print("✓ Enrollments, progress, certificate and achievements created")
        
        print("\n✅ Database initialized successfully!")
        print("\nDemo Credentials:")
        print("  Username: demo")
        print("  Password: demo123")
        print("\nOr:")
        print("  Username: john")
        print("  Password: password123")

if __name__ == '__main__':
    init_database()
