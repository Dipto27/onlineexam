# Contributing to Online Exam Portal

Thank you for your interest in contributing!

## Getting Started

1. Fork the repository on GitHub.
2. Clone your fork locally:
   ```bash
   git clone https://github.com/<your-username>/onlineexam.git
   cd onlineexam
   ```
3. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` (or export environment variables) and run migrations:
   ```bash
   cp .env.example .env
   python manage.py migrate
   ```

## Development Workflow

- Create a feature branch from `master`:
  ```bash
  git checkout -b feat/your-feature-name
  ```
- Follow PEP 8 style guidelines and keep functions focused and readable.
- Add or update automated tests in `exams/tests.py` or `users/tests.py`.
- Run system checks and tests before opening a pull request:
  ```bash
  python manage.py check
  python manage.py test
  ```

## Pull Request Expectations

- Keep pull requests focused on a single concern.
- Describe what changed, why, and how it was tested.
- Ensure all GitHub Actions CI checks pass.
