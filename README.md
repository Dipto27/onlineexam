# University Online Examination Portal

A Django-based web application for managing and taking online university examinations, supporting student, teacher, and administrator roles.

## Features

- **Role-Based Access Control**: Separate dashboards and permissions for students, teachers, and administrators (`users.CustomUser`).
- **Teacher Workflows**:
  - Create and delete examinations with configurable duration, pass marks, and optional start/end schedule (`start_time`, `end_time`).
  - Add and delete multiple-choice questions and answer choices.
  - View student submissions, pass/fail counts, and export exam results as CSV.
- **Student Workflows**:
  - Browse and search available examinations.
  - Take timed examinations with server-side schedule enforcement and atomic submission handling.
  - Duplicate submission prevention (enforced both in views and at the database level via `UniqueConstraint`).
  - View personal submission history and per-question answer breakdown.
- **JSON API Endpoints**:
  - `/exams/api/exams/` — List available exams.
  - `/exams/api/exams/<exam_id>/` — Retrieve exam details and questions.
  - `/exams/api/results/` — Retrieve the authenticated student's results.

## Technology Stack

- **Backend**: Python 3.12+, Django 4.2.16
- **Frontend**: Django Templates, HTML, CSS, JavaScript
- **Database**: SQLite (default for local development), PostgreSQL-compatible via environment variables
- **Static Files / WSGI**: WhiteNoise, Gunicorn

## Project Structure

```text
onlineexam/
├── exam_portal/          # Django project settings, URLs, WSGI
├── exams/                # Exam, Question, Choice, Submission models, views, forms, tests
├── users/                # CustomUser model, authentication, role-based dashboards
├── templates/            # HTML templates for auth, dashboards, and exams
├── static/               # CSS assets
├── .github/workflows/    # GitHub Actions CI workflow
├── .env.example          # Environment variable template
├── requirements.txt      # Python dependencies
└── manage.py
```

## Local Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Dipto27/onlineexam.git
   cd onlineexam
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables** (optional for local SQLite development):
   ```bash
   cp .env.example .env
   ```

5. **Apply database migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

## Running Tests

```bash
python manage.py check
python manage.py test
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Security

Please report security vulnerabilities responsibly as described in [SECURITY.md](SECURITY.md).

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
