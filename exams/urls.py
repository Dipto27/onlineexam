from django.urls import path
from . import views

urlpatterns = [
    # Teacher URLs
    path('teacher/exams/', views.teacher_exam_list, name='teacher_exam_list'),
    path('teacher/exams/create/', views.teacher_exam_create, name='teacher_exam_create'),
    path('teacher/exams/<int:exam_id>/delete/', views.teacher_exam_delete, name='teacher_exam_delete'),
    path('teacher/exams/<int:exam_id>/submissions/', views.teacher_exam_submissions, name='teacher_exam_submissions'),
    path('teacher/exams/<int:exam_id>/export-csv/', views.teacher_exam_export_csv, name='teacher_exam_export_csv'),
    path('teacher/exams/<int:exam_id>/add_question/', views.teacher_question_add, name='teacher_question_add'),
    path('teacher/exams/<int:exam_id>/questions/<int:question_id>/delete/', views.teacher_question_delete, name='teacher_question_delete'),
    
    # Student URLs
    path('student/exams/', views.student_exam_list, name='student_exam_list'),
    path('student/exams/<int:exam_id>/take/', views.student_exam_take, name='student_exam_take'),
    path('student/results/', views.student_results, name='student_results'),
    path('student/results/<int:submission_id>/', views.student_submission_detail, name='student_submission_detail'),

    # JSON APIs
    path('api/exams/', views.api_exam_list, name='api_exam_list'),
    path('api/exams/<int:exam_id>/', views.api_exam_detail, name='api_exam_detail'),
    path('api/results/', views.api_student_results, name='api_student_results'),
]
