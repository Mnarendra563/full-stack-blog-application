# 🚀 Full Stack Blog Management System

A production-ready, feature-rich Full Stack web application built with **Django 5+**, **Django REST Framework (DRF)**, and **Bootstrap 5.3**.

## ✨ Features
*   **Role-Based Access Control (RBAC)**: Secure permission groups (`Administrator`, `Editor`, `Viewer`) overriding Django's default permissions.
*   **Content Management (CRUD)**: Editors can create, read, update, and delete their own posts directly from a beautiful frontend UI.
*   **Community Interactions**: Viewers can like, bookmark, and comment on blog posts.
*   **Advanced Data Handling**: Built-in Search, Category Filtering, and Pagination.
*   **RESTful API**: Exposes a JSON API endpoint for posts using Django REST Framework.
*   **Responsive UI**: Fully styled with Bootstrap 5.3 (Cards, Badges, Modals, Grid system).

---

## 📁 Project Structure

```text
project_fullstack/
├── venv/                       # Python Virtual Environment
├── db.sqlite3                  # SQLite Database
├── manage.py                   # Django's command-line utility for administrative tasks
├── README.md                   # This file
├── CODE_EXPLANATION.md         # Detailed line-by-line code explanation
└── blog_project/               # Main Django Project Container
    ├── settings.py             # Project-wide configurations (DB, Installed Apps, Auth)
    ├── urls.py                 # Master URL Router
    ├── templates/              # HTML Templates (Frontend)
    │   ├── base.html           # Master layout containing CSS/JS
    │   ├── navbar.html         # Navigation and Search Bar
    │   ├── home.html           # Blog List View with Pagination
    │   ├── post_detail.html    # Single Post View with Comments & Likes
    │   ├── post_form.html      # Create/Edit Post Form
    │   └── post_confirm_delete.html # Deletion confirmation
    │
    └── api/                    # The core Django App handling the logic
        ├── models.py           # Database Schema (User, Post, Category, Tag, Comment)
        ├── views.py            # Business Logic & Class-Based Views
        ├── urls.py             # App-specific URL Router
        ├── forms.py            # Form Validation & HTML Form Generation
        ├── serializers.py      # DRF JSON Serializers
        ├── admin.py            # Django Admin Panel Configuration
        └── management/commands/setup_roles.py # Automation script for security roles
```

---

## 🚀 How to Run the Project Locally

### 1. Activate the Virtual Environment
Open your terminal inside the `project_fullstack` folder and run:
```bash
# On Mac/Linux
source venv/bin/activate

# On Windows
# .\venv\Scripts\activate
```

### 2. Apply Database Migrations (If not already done)
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Setup Security Roles
Run our custom automation script to create the Administrator, Editor, and Viewer groups:
```bash
python manage.py setup_roles
```

### 4. Create an Administrator Account
```bash
python manage.py createsuperuser
# Follow the prompts to set a username, email, and password.
```

### 5. Start the Server
```bash
python manage.py runserver
```

---

## 🌐 Navigating the App

Once the server is running, visit `http://localhost:8000` in your web browser.

*   **Frontend**: `http://localhost:8000/`
*   **Django Admin Panel**: `http://localhost:8000/admin/` (Login with your superuser account)
*   **REST API JSON Endpoint**: `http://localhost:8000/api/posts/`
