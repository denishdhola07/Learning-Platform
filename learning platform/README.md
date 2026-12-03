# 🎓 AI Learning Platform

A full-stack e-learning web app built with **Flask** and **SQLite**. Students can sign up, enroll in courses, work through lessons, track progress, earn XP, achievements and certificates, review courses, and ask questions to a built-in AI study assistant.

![Python](https://img.shields.io/badge/python-3.8%2B-blue) ![Flask](https://img.shields.io/badge/flask-2.3-black) ![License](https://img.shields.io/badge/license-MIT-green)

## ✨ Features

| Area | What you can do |
|------|-----------------|
| **Accounts** | Sign up (with validation), log in with username *or* email, "remember me", edit profile, change password |
| **Courses** | Browse the catalog, search by keyword, filter by category, paginate, view course details |
| **Learning** | Enroll / leave a course, watch lessons, mark lessons complete, previous/next lesson navigation, per-lesson progress tracking |
| **Gamification** | XP & levels, 7 achievements (First Step, Course Master, Week Warrior streak, …), global leaderboard |
| **Certificates** | Issued automatically when a course is completed, each with a unique verification code; printable / save as PDF; shareable |
| **Reviews** | 1–5 star ratings and comments (enrolled students only) |
| **AI Assistant** | Keyword-based chat bot covering Python, JavaScript, web dev, ML, databases and Git; chat history saved per user |
| **Recommendations** | Personalised course suggestions based on the categories you study |
| **Dashboard** | Courses in progress / completed, average progress, recent activity |
| **Settings** | Notification & privacy preferences, hide yourself from the leaderboard, **download all your data (JSON)**, delete account |
| **Security** | Hashed passwords, CSRF protection on every form and AJAX call, safe login redirects, custom 404/500 pages |

## 🛠 Tech Stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF (CSRF)
- **Database:** SQLite (any SQLAlchemy database works via `DATABASE_URL`)
- **Frontend:** Jinja2 templates, Tailwind CSS, vanilla JavaScript, Font Awesome, SweetAlert2
- **Testing:** pytest (+ GitHub Actions CI)

## 🚀 Getting Started

### Quick start (scripts)

```bash
cd app
run.bat        # Windows
./run.sh       # macOS / Linux
```

The script creates a virtual environment, installs dependencies, creates the database with sample data (first run only) and starts the server.

### Manual setup

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>/app

python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
python init_db.py              # creates instance/learning_platform.db with demo data
python app.py
```

Open **http://localhost:5000**.

### Demo accounts

| Username | Password |
|----------|----------|
| `demo` | `demo123` |
| `john` | `password123` |

> `python init_db.py` **resets** the database. Run it again whenever you want fresh sample data (and after pulling changes that modify the database models).

## ⚙️ Configuration

Copy `app/.env.example` to `app/.env` and change the values:

| Variable | Default | Purpose |
|----------|---------|---------|
| `SECRET_KEY` | dev placeholder | **Set a long random value in production** |
| `DATABASE_URL` | `sqlite:///learning_platform.db` | SQLAlchemy database URL |
| `FLASK_ENV` | `development` | `development`, `production` or `testing` |
| `PORT` | `5000` | Port for `python app.py` |

## 🧪 Running Tests

```bash
cd app
python -m pytest -q
```

The tests cover authentication, the full enroll → lessons → certificate flow, reviews, chat, settings, data export, account deletion and CSRF protection. They run automatically on every push via GitHub Actions.

## 📁 Project Structure

```
.
├── app/
│   ├── app.py              # Flask app, blueprints, error handlers
│   ├── config.py           # Development / production / testing settings
│   ├── database.py         # SQLAlchemy instance
│   ├── models.py           # User, Course, Lesson, Enrollment, LessonProgress, Review, ...
│   ├── gamification.py     # XP, achievements, streaks and certificates
│   ├── init_db.py          # Creates the database with sample data
│   ├── routes/             # auth, courses, dashboard, profile, chat, advanced
│   ├── templates/          # Jinja2 pages (+ advanced/ and errors/)
│   ├── static/             # CSS and JavaScript
│   ├── tests/              # pytest suite
│   ├── requirements.txt
│   └── run.bat / run.sh    # One-click start scripts
├── docs/                   # Guides, feature docs and design system notes
└── .github/workflows/      # CI: runs the tests on every push
```

## 🔌 Main Routes

| URL | Description |
|-----|-------------|
| `/` | Home page |
| `/signup`, `/login`, `/logout` | Authentication |
| `/courses/` | Catalog (`?q=` search, `?category=` filter) |
| `/courses/<id>` | Course details, enroll / leave |
| `/courses/<id>/lesson/<lesson_id>` | Lesson player |
| `/dashboard/` | Learning dashboard |
| `/profile/`, `/profile/edit`, `/profile/settings`, `/profile/my-courses` | Profile & settings |
| `/profile/export` | Download your data as JSON |
| `/chat/` | AI study assistant |
| `/advanced/leaderboard` | Global XP leaderboard |
| `/advanced/achievements`, `/advanced/certificates` | Your achievements and certificates |
| `/advanced/certificates/<code>` | Public certificate verification page |
| `/advanced/recommendations` | Personalised course recommendations |
| `/advanced/api/stats`, `/advanced/api/search`, `/advanced/api/trending` | JSON APIs |

## 📄 License

Released under the [MIT License](LICENSE).
