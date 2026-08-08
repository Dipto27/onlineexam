from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Exam, Question, Choice, Submission
from .forms import ExamForm, QuestionForm, ChoiceForm

def is_teacher(user):
    return user.is_authenticated and user.is_teacher

def is_student(user):
    return user.is_authenticated and user.is_student

@login_required
@user_passes_test(is_teacher)
def teacher_exam_list(request):
    exams = Exam.objects.filter(teacher=request.user).order_by('-created_at')
    return render(request, 'exams/teacher_exam_list.html', {'exams': exams})

@login_required
@user_passes_test(is_teacher)
def teacher_exam_create(request):
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.teacher = request.user
            exam.save()
            return redirect('teacher_exam_list')
    else:
        form = ExamForm()
    return render(request, 'exams/teacher_exam_create.html', {'form': form})

@login_required
@user_passes_test(is_teacher)
def teacher_question_add(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    
    if request.method == 'POST':
        q_form = QuestionForm(request.POST)
        
        # We assume 4 choices for simplicity
        c_forms = [ChoiceForm(request.POST, prefix=str(i)) for i in range(4)]
        
        if q_form.is_valid() and all(c.is_valid() for c in c_forms):
            question = q_form.save(commit=False)
            question.exam = exam
            question.save()
            
            for c_form in c_forms:
                choice = c_form.save(commit=False)
                choice.question = question
                choice.save()
            
            return redirect('teacher_question_add', exam_id=exam.id)
    else:
        q_form = QuestionForm()
        c_forms = [ChoiceForm(prefix=str(i)) for i in range(4)]
        
    return render(request, 'exams/teacher_question_add.html', {
        'exam': exam,
        'q_form': q_form,
        'c_forms': c_forms
    })

@login_required
@user_passes_test(is_student)
def student_exam_list(request):
    # Only show exams that the student hasn't taken yet
    taken_exam_ids = Submission.objects.filter(student=request.user).values_list('exam_id', flat=True)
    available_exams = Exam.objects.exclude(id__in=taken_exam_ids).order_by('-created_at')
    return render(request, 'exams/student_exam_list.html', {'exams': available_exams})

@login_required
@user_passes_test(is_student)
def student_exam_take(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    # Prevent retaking
    if Submission.objects.filter(student=request.user, exam=exam).exists():
        return redirect('student_results')

    questions = exam.questions.all()
    
    if request.method == 'POST':
        score = 0
        for question in questions:
            selected_choice_id = request.POST.get(f'question_{question.id}')
            if selected_choice_id:
                try:
                    choice = Choice.objects.get(id=selected_choice_id, question=question)
                    if choice.is_correct:
                        score += question.marks
                except Choice.DoesNotExist:
                    pass
        
        Submission.objects.create(student=request.user, exam=exam, score=score)
        return redirect('student_results')
        
    return render(request, 'exams/student_exam_take.html', {'exam': exam, 'questions': questions})

@login_required
@user_passes_test(is_student)
def student_results(request):
    submissions = Submission.objects.filter(student=request.user).order_by('-submitted_at')
    return render(request, 'exams/student_results.html', {'submissions': submissions})
