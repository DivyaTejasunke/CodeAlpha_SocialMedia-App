# 🌐 SocialSpace — Mini Social Media Platform

A full-featured social media platform built with **Django 4.2**, **Bootstrap 5**, **SQLite** (PostgreSQL-ready), and **Django REST Framework**.

---

## 📁 Project Structure

```
socialmedia/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
│
├── socialmedia/               # Django project config
│   ├── __init__.py
│   ├── settings.py            # All settings (SQLite + PostgreSQL-ready)
│   ├── urls.py                # Root URL configuration
│   └── wsgi.py
│
├── core/                      # Main application
│   ├── models.py              # User, Profile, Post, Comment, Like, Follow, Notification, SavedPost
│   ├── views.py               # All web views (23 view functions)
│   ├── urls.py                # Web URL patterns
│   ├── api_views.py           # Django REST Framework API views
│   ├── api_urls.py            # REST API URL patterns
│   ├── serializers.py         # DRF serializers
│   ├── forms.py               # Django forms
│   ├── admin.py               # Custom admin configuration
│   ├── signals.py             # Auto-create Profile, Notification triggers
│   ├── context_processors.py  # Notifications count, dark mode
│   ├── apps.py                # App config (registers signals)
│   ├── tests.py               # Unit tests (models + views + API)
│   └── templatetags/
│       ├── __init__.py
│       └── core_tags.py       # Custom template filters
│
├── templates/
│   ├── base.html              # Base layout (navbar, sidebar, dark mode)
│   ├── core/
│   │   ├── _post_card.html    # Reusable post card partial
│   │   ├── feed.html          # Personalised home feed
│   │   ├── explore.html       # All posts (public)
│   │   ├── profile.html       # User profile page
│   │   ├── edit_profile.html  # Edit profile form
│   │   ├── post_detail.html   # Single post + comments
│   │   ├── edit_post.html     # Edit post form
│   │   ├── edit_comment.html  # Edit comment form
│   │   ├── search.html        # Search results (posts + people)
│   │   ├── notifications.html # Notification list
│   │   ├── saved_posts.html   # Bookmarked posts
│   │   └── follow_list.html   # Followers / Following list
│   └── registration/
│       ├── login.html
│       ├── register.html
│       ├── password_reset.html
│       ├── password_reset_done.html
│       ├── password_reset_confirm.html
│       └── password_reset_complete.html
│
├── static/
│   ├── css/main.css           # Full custom stylesheet (dark + light mode)
│   └── js/main.js             # AJAX likes/follows/comments, dark mode, toasts
│
├── scripts/
│   └── seed_data.py           # Sample data generator
│
└── media/                     # Uploaded files (git-ignored)
```

---

## 🗃️ ER Diagram

```
┌─────────────────┐       ┌─────────────────────┐
│   auth.User     │──1:1──│       Profile        │
│─────────────────│       │─────────────────────│
│ id (PK)         │       │ user (FK, unique)    │
│ username        │       │ bio                  │
│ email           │       │ avatar               │
│ password        │       │ website              │
│ first_name      │       │ location             │
│ last_name       │       │ created_at           │
│ date_joined     │       └─────────────────────┘
└────────┬────────┘
         │ 1:N
         ▼
┌─────────────────┐       ┌─────────────────────┐
│      Post       │──1:N──│       Comment        │
│─────────────────│       │─────────────────────│
│ id (PK)         │       │ id (PK)              │
│ author (FK→User)│       │ post (FK→Post)       │
│ content         │       │ author (FK→User)     │
│ image           │       │ content              │
│ created_at      │       │ created_at           │
│ is_edited       │       │ is_edited            │
└────────┬────────┘       └─────────────────────┘
         │
    ┌────┴────────────────────────────┐
    │                                 │
    ▼ 1:N                             ▼ 1:N
┌──────────┐                 ┌──────────────┐
│   Like   │                 │  SavedPost   │
│──────────│                 │──────────────│
│ user(FK) │                 │ user(FK)     │
│ post(FK) │                 │ post(FK)     │
│ unique   │                 │ unique       │
└──────────┘                 └──────────────┘

┌──────────────────┐         ┌──────────────────────┐
│      Follow      │         │     Notification     │
│──────────────────│         │──────────────────────│
│ follower(FK→User)│         │ recipient(FK→User)   │
│ following(FK→User│         │ sender(FK→User)      │
│ unique together  │         │ notification_type    │
│ created_at       │         │ post(FK, nullable)   │
└──────────────────┘         │ comment(FK, nullable)│
                             │ is_read              │
                             └──────────────────────┘
```

---

## ⚡ Quick Start

### 1. Clone & set up virtual environment

```bash
git clone <your-repo-url>
cd socialmedia

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment (optional)

```bash
cp .env.example .env
# Edit .env with your values (SECRET_KEY, email, etc.)
```

### 4. Apply database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a superuser

```bash
python manage.py createsuperuser
```

### 6. Seed sample data (optional but recommended)

```bash
python manage.py shell -c "exec(open('scripts/seed_data.py').read())"
```

### 7. Collect static files (production only)

```bash
python manage.py collectstatic
```

### 8. Run the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.

---

## 🔑 Default Accounts (after seeding)

| Username | Password       | Role      |
|----------|----------------|-----------|
| admin    | admin123       | Superuser |
| alice    | password123    | User      |
| bob      | password123    | User      |
| carol    | password123    | User      |
| dave     | password123    | User      |
| emma     | password123    | User      |
| frank    | password123    | User      |

---

## 🌐 URL Reference

| Path                              | View                 | Auth?  |
|-----------------------------------|----------------------|--------|
| `/`                               | Home feed            | ✅      |
| `/explore/`                       | All posts            | ❌      |
| `/register/`                      | Register             | ❌      |
| `/login/`                         | Login                | ❌      |
| `/logout/`                        | Logout               | ✅      |
| `/profile/<username>/`            | User profile         | ❌      |
| `/edit-profile/`                  | Edit profile         | ✅      |
| `/post/create/`                   | Create post          | ✅      |
| `/post/<pk>/`                     | Post detail          | ❌      |
| `/post/<pk>/edit/`                | Edit post            | ✅      |
| `/post/<pk>/delete/`              | Delete post          | ✅      |
| `/post/<pk>/like/`                | Like toggle (AJAX)   | ✅      |
| `/post/<pk>/save/`                | Save toggle (AJAX)   | ✅      |
| `/post/<pk>/comment/`             | Add comment          | ✅      |
| `/follow/<username>/`             | Follow toggle (AJAX) | ✅      |
| `/profile/<username>/followers/`  | Followers list       | ❌      |
| `/profile/<username>/following/`  | Following list       | ❌      |
| `/search/`                        | Search               | ❌      |
| `/notifications/`                 | Notifications        | ✅      |
| `/saved/`                         | Saved posts          | ✅      |
| `/toggle-dark-mode/`              | Dark mode toggle     | ❌      |
| `/admin/`                         | Admin dashboard      | ✅ staff |

---

## 🔌 REST API Reference

Base URL: `/api/`
Authentication: `Token <token>` header (get token from `/api/login/`)

| Method | Endpoint                       | Description              |
|--------|-------------------------------|--------------------------|
| POST   | `/api/register/`              | Create account           |
| POST   | `/api/login/`                 | Get auth token           |
| POST   | `/api/logout/`                | Invalidate token         |
| GET    | `/api/profile/<username>/`    | Get profile              |
| GET    | `/api/posts/`                 | List posts               |
| POST   | `/api/posts/`                 | Create post              |
| GET    | `/api/posts/<pk>/`            | Get post                 |
| PUT    | `/api/posts/<pk>/`            | Update post              |
| DELETE | `/api/posts/<pk>/`            | Delete post              |
| POST   | `/api/posts/<pk>/like/`       | Toggle like              |
| GET    | `/api/posts/<pk>/comments/`   | List comments            |
| POST   | `/api/posts/<pk>/comments/`   | Add comment              |
| PUT    | `/api/comments/<pk>/`         | Edit comment             |
| DELETE | `/api/comments/<pk>/`         | Delete comment           |
| POST   | `/api/follow/<username>/`     | Toggle follow            |
| GET    | `/api/notifications/`         | List notifications       |

### API Example (cURL)

```bash
# Register
curl -X POST http://127.0.0.1:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"t@t.com","password":"Pass1234","password2":"Pass1234"}'

# Login
curl -X POST http://127.0.0.1:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"password123"}'

# Create post (replace TOKEN)
curl -X POST http://127.0.0.1:8000/api/posts/ \
  -H "Authorization: Token TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content":"Hello from the API!"}'

# Like a post
curl -X POST http://127.0.0.1:8000/api/posts/1/like/ \
  -H "Authorization: Token TOKEN"
```

---

## 🧪 Running Tests

```bash
# All tests
python manage.py test core

# Specific test module
python manage.py test core.tests.PostModelTest
python manage.py test core.tests.PostAPITest

# With verbosity
python manage.py test core -v 2
```

---

## 🚀 Deployment Guide

### Option A — Heroku

```bash
pip install gunicorn whitenoise
echo "web: gunicorn socialmedia.wsgi" > Procfile
heroku create my-socialspace
heroku config:set SECRET_KEY=... DEBUG=False ALLOWED_HOSTS=my-socialspace.herokuapp.com
git push heroku main
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

### Option B — Ubuntu VPS (Nginx + Gunicorn)

```bash
# Install
sudo apt update && sudo apt install python3-pip nginx
pip install gunicorn

# Gunicorn service: /etc/systemd/system/socialspace.service
# [Unit] Description=SocialSpace Gunicorn
# [Service] ExecStart=/path/to/venv/bin/gunicorn socialmedia.wsgi:application
# [Install] WantedBy=multi-user.target

sudo systemctl start socialspace
sudo systemctl enable socialspace

# Nginx /etc/nginx/sites-available/socialspace
# server { listen 80; server_name yourdomain.com;
#   location / { proxy_pass http://127.0.0.1:8000; }
#   location /static/ { alias /path/to/staticfiles/; }
#   location /media/  { alias /path/to/media/; } }
```

### Switch to PostgreSQL

In `settings.py`, uncomment the PostgreSQL `DATABASES` block and set these env vars:
```
DB_NAME=socialspace DB_USER=postgres DB_PASSWORD=... DB_HOST=localhost DB_PORT=5432
```

---

## ✨ Features Summary

| Feature               | Status |
|-----------------------|--------|
| Registration / Login  | ✅      |
| Password reset (email)| ✅      |
| User profiles         | ✅      |
| Profile picture upload| ✅      |
| Post CRUD             | ✅      |
| Image uploads on posts| ✅      |
| Like / Unlike (AJAX)  | ✅      |
| Comments (AJAX)       | ✅      |
| Follow / Unfollow     | ✅      |
| Personalised feed     | ✅      |
| Notifications         | ✅      |
| Save / Bookmark posts | ✅      |
| Search posts & users  | ✅      |
| Dark / Light mode     | ✅      |
| Responsive layout     | ✅      |
| Admin dashboard       | ✅      |
| REST API (DRF)        | ✅      |
| Unit + API tests      | ✅      |
| PostgreSQL-ready      | ✅      |

---

Built with ❤️ using **Django 4.2 · Bootstrap 5 · DRF 3.14 · SQLite/PostgreSQL**
