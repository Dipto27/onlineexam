import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.utils import timezone
from .models import Exam, Question, Choice, Submission, SubmissionAnswer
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
    query = request.GET.get('q', '').strip()
    taken_exam_ids = Submission.objects.filter(student=request.user).values_list('exam_id', flat=True)
    available_exams = Exam.objects.exclude(id__in=taken_exam_ids).order_by('-created_at')
    if query:
        available_exams = available_exams.filter(title__icontains=query)
    return render(request, 'exams/student_exam_list.html', {'exams': available_exams, 'query': query})

@login_required
@user_passes_test(is_student)
def student_exam_take(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    # Prevent retaking
    if Submission.objects.filter(student=request.user, exam=exam).exists():
        return redirect('student_results')

    now = timezone.now()
    if exam.start_time and now < exam.start_time:
        messages.error(request, 'This exam has not started yet.')
        return redirect('student_exam_list')
    if exam.end_time and now > exam.end_time:
        messages.error(request, 'This exam has already ended.')
        return redirect('student_exam_list')

    questions = exam.questions.all()
    
    if request.method == 'POST':
        score = 0
        answer_records = []
        for question in questions:
            selected_choice_id = request.POST.get(f'question_{question.id}')
            selected_choice = None
            is_corr = False
            if selected_choice_id:
                try:
                    selected_choice = Choice.objects.get(id=selected_choice_id, question=question)
                    if selected_choice.is_correct:
                        score += question.marks
                        is_corr = True
                except Choice.DoesNotExist:
                    pass
            answer_records.append((question, selected_choice, is_corr))

        try:
            with transaction.atomic():
                submission = Submission.objects.create(student=request.user, exam=exam, score=score)
                SubmissionAnswer.objects.bulk_create([
                    SubmissionAnswer(
                        submission=submission,
                        question=q,
                        selected_choice=sc,
                        is_correct=ic,
                    )
                    for q, sc, ic in answer_records
                ])
        except IntegrityError:
            messages.info(request, 'You have already submitted this exam.')
            return redirect('student_results')
        return redirect('student_submission_detail', submission_id=submission.id)
        
    return render(request, 'exams/student_exam_take.html', {'exam': exam, 'questions': questions})

@login_required
@user_passes_test(is_student)
def student_results(request):
    submissions = Submission.objects.filter(student=request.user).select_related('exam').order_by('-submitted_at')
    return render(request, 'exams/student_results.html', {'submissions': submissions})


@login_required
@user_passes_test(is_student)
def student_submission_detail(request, submission_id):
    submission = get_object_or_404(Submission, id=submission_id, student=request.user)
    answers = submission.answers.select_related('question', 'selected_choice').prefetch_related('question__choices')
    return render(request, 'exams/student_submission_detail.html', {
        'submission': submission,
        'answers': answers,
    })


@login_required
@user_passes_test(is_teacher)
def teacher_exam_submissions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    submissions = exam.submissions.select_related('student').order_by('-submitted_at')
    passed_count = sum(1 for s in submissions if s.passed())
    return render(request, 'exams/teacher_exam_submissions.html', {
        'exam': exam,
        'submissions': submissions,
        'passed_count': passed_count,
    })


@login_required
@user_passes_test(is_teacher)
def teacher_exam_export_csv(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    submissions = exam.submissions.select_related('student').order_by('-submitted_at')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="exam_{exam.id}_results.csv"'
    writer = csv.writer(response)
    writer.writerow(['Student', 'Score', 'Total Marks', 'Passed', 'Submitted At'])
    total_marks = exam.total_marks()
    for sub in submissions:
        writer.writerow([
            sub.student.username,
            sub.score,
            total_marks,
            'Yes' if sub.passed() else 'No',
            sub.submitted_at.isoformat(),
        ])
    return response


@login_required
@user_passes_test(is_teacher)
@require_POST
def teacher_exam_delete(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    exam.delete()
    messages.success(request, 'Exam deleted successfully.')
    return redirect('teacher_exam_list')


@login_required
@user_passes_test(is_teacher)
@require_POST
def teacher_question_delete(request, exam_id, question_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    question = get_object_or_404(Question, id=question_id, exam=exam)
    question.delete()
    messages.success(request, 'Question deleted.')
    return redirect('teacher_question_add', exam_id=exam.id)


@login_required
def api_exam_list(request):
    exams = Exam.objects.select_related('teacher').order_by('-created_at')
    data = [
        {
            'id': e.id,
            'title': e.title,
            'description': e.description,
            'teacher': e.teacher.username,
            'question_count': e.questions.count(),
            'created_at': e.created_at.isoformat(),
        }
        for e in exams
    ]
    return JsonResponse({'exams': data})


@login_required
def api_exam_detail(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    questions = []
    for q in exam.questions.prefetch_related('choices').all():
        questions.append({
            'id': q.id,
            'text': q.text,
            'marks': q.marks,
            'choices': [{'id': c.id, 'text': c.text} for c in q.choices.all()],
        })
    return JsonResponse({
        'id': exam.id,
        'title': exam.title,
        'description': exam.description,
        'teacher': exam.teacher.username,
        'questions': questions,
    })


@login_required
def api_student_results(request):
    submissions = Submission.objects.filter(student=request.user).select_related('exam').order_by('-submitted_at')
    data = [
        {
            'id': s.id,
            'exam_id': s.exam_id,
            'exam_title': s.exam.title,
            'score': s.score,
            'submitted_at': s.submitted_at.isoformat(),
        }
        for s in submissions
    ]
    return JsonResponse({'results': data})
