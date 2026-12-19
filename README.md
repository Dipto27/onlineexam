# University Online Examination Portal

[![Django CI](https://github.com/Dipto27/onlineexam/actions/workflows/django-tests.yml/badge.svg)](https://github.com/Dipto27/onlineexam/actions/workflows/django-tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Django 4.2](https://img.shields.io/badge/Django-4.2-green.svg)](https://www.djangoproject.com/)

A Django-based web application for managing and taking online university examinations, with role-based access for **Students**, **Teachers**, and **Administrators**.

---

## Features

| Role | Capabilities |
| :--- | :--- |
| **Teacher** | Create/delete exams with duration, pass marks, and optional start/end windows; add/delete MCQs; view submissions & pass/fail stats; export results as CSV |
| **Student** | Browse & search available exams; take timed exams with server-side schedule enforcement; duplicate submission prevention; view personal results & answer breakdown |
| **Admin** | System-wide overview dashboard and Django Admin management |

### JSON API Endpoints
- `GET /exams/api/exams/` — List available exams
- `GET /exams/api/exams/<exam_id>/` — Retrieve exam details and questions
- `GET /exams/api/results/` — Retrieve the authenticated student's results

---

## Tech Stack

- **Backend**: Python 3.12+, Django 4.2.16
- **Frontend**: Django Templates, HTML, CSS, JavaScript
- **Database**: SQLite (local development), PostgreSQL-compatible via environment variables
- **Static & WSGI**: WhiteNoise, Gunicorn

---

## Project Structure

```text
onlineexam/
├── exam_portal/          # Project settings, URLs, WSGI
├── exams/                # Exam, Question, Choice, Submission models, views, forms, tests
├── users/                # CustomUser model, authentication, role-based dashboards, tests
├── templates/            # HTML templates for auth, dashboards, and exams
├── static/               # CSS assets
├── .github/workflows/    # GitHub Actions CI workflow
├── .env.example          # Environment variable template
├── requirements.txt      # Python dependencies
└── manage.py
```

---

## Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/Dipto27/onlineexam.git
   cd onlineexam
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables** *(optional for local SQLite)*
   ```bash
   cp .env.example .env
   ```

4. **Run migrations & start the server**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

---

## Running Tests

```bash
python manage.py check
python manage.py test
```

---

## Contributing & Security

- **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- **Security**: Report vulnerabilities responsibly via [SECURITY.md](SECURITY.md).
- **License**: Licensed under the [MIT License](LICENSE).
