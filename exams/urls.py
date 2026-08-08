from django.urls import path
from . import views

urlpatterns = [
    # Teacher URLs
    path('teacher/exams/', views.teacher_exam_list, name='teacher_exam_list'),
    path('teacher/exams/create/', views.teacher_exam_create, name='teacher_exam_create'),
    path('teacher/exams/<int:exam_id>/add_question/', views.teacher_question_add, name='teacher_question_add'),
    
    # Student URLs
    path('student/exams/', views.student_exam_list, name='student_exam_list'),
    path('student/exams/<int:exam_id>/take/', views.student_exam_take, name='student_exam_take'),
    path('student/results/', views.student_results, name='student_results'),
]
