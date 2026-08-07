# 🎓 University Exam Portal

![Django Version](https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python Version](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![UI](https://img.shields.io/badge/UI-Glassmorphism-FF4154?style=for-the-badge)

An end-to-end, robust online exam portal built with Django. Designed with a premium, responsive, and animated user interface using modern Vanilla CSS (Glassmorphism).

## ✨ Features

- **Role-Based Access Control:** Secure and distinct views for Students, Teachers, and Administrators.
- **Teacher Dashboard:** Create, manage, and grade multiple-choice or subjective exams easily.
- **Student Dashboard:** Browse available exams, participate seamlessly, and track results and grades.
- **Admin Dashboard:** Centralized user management and system settings configuration.
- **Premium UI/UX:** Stunning glassmorphism design with smooth CSS micro-animations, vibrant gradients, and fully responsive layouts.

## 🚀 Getting Started

Follow these instructions to get a copy of the project up and running on your local machine for development and testing.

### Prerequisites

You need Python installed on your system.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Dipto27/onlineexam.git
   cd onlineexam
   ```

2. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install django
   ```

4. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

6. **Access the portal:**
   Open your browser and navigate to `http://127.0.0.1:8000/`

## 🎨 UI Preview

The portal features a dark-themed, glassmorphism UI. Key design elements include:
- Blur backdrops and translucent cards.
- Gradient typography and animated backgrounds.
- Fluid transitions and hover effects for enhanced interactivity.

## 🛠️ Technology Stack

- **Backend:** Python, Django
- **Frontend:** HTML5, Custom Vanilla CSS, JavaScript
- **Database:** SQLite (Default, configurable for PostgreSQL)

## 📄 License

This project is open-source and available for educational purposes.
