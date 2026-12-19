from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(username=form.cleaned_data.get('username'), password=form.cleaned_data.get('password'))
            if user is not None:
                login(request, user)
                return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})

@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard_view(request):
    from exams.models import Exam, Submission, Question
    from django.db.models import Avg

    if request.user.is_admin:
        context = {
            'total_exams': Exam.objects.count(),
            'total_questions': Question.objects.count(),
            'total_submissions': Submission.objects.count(),
            'recent_exams': Exam.objects.order_by('-created_at')[:5],
        }
        return render(request, 'users/admin_dashboard.html', context)
    elif request.user.is_teacher:
        teacher_exams = Exam.objects.filter(teacher=request.user).order_by('-created_at')
        total_submissions = Submission.objects.filter(exam__teacher=request.user).count()
        context = {
            'total_exams': teacher_exams.count(),
            'total_questions': Question.objects.filter(exam__teacher=request.user).count(),
            'total_submissions': total_submissions,
            'recent_exams': teacher_exams[:5],
        }
        return render(request, 'users/teacher_dashboard.html', context)
    else:
        submissions = Submission.objects.filter(student=request.user).select_related('exam').order_by('-submitted_at')
        taken_ids = submissions.values_list('exam_id', flat=True)
        available_exams = Exam.objects.exclude(id__in=taken_ids).order_by('-created_at')
        avg_score = submissions.aggregate(avg=Avg('score'))['avg'] or 0
        context = {
            'available_count': available_exams.count(),
            'completed_count': submissions.count(),
            'avg_score': round(avg_score, 1),
            'available_exams': available_exams[:5],
            'recent_submissions': submissions[:5],
        }
        return render(request, 'users/student_dashboard.html', context)
