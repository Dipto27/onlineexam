from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import Exam, Question, Choice, Submission

User = get_user_model()


class OnlineExamPortalTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username='teacher1', password='StrongPassword123!', is_teacher=True
        )
        self.other_teacher = User.objects.create_user(
            username='teacher2', password='StrongPassword123!', is_teacher=True
        )
        self.student = User.objects.create_user(
            username='student1', password='StrongPassword123!', is_student=True
        )
        self.other_student = User.objects.create_user(
            username='student2', password='StrongPassword123!', is_student=True
        )
        self.exam = Exam.objects.create(
            title='Midterm Exam',
            description='Core CS fundamentals',
            teacher=self.teacher,
            duration_minutes=45,
            pass_marks=2,
        )
        self.question = Question.objects.create(
            exam=self.exam, text='What is 2 + 2?', marks=2
        )
        self.choice_wrong = Choice.objects.create(
            question=self.question, text='3', is_correct=False
        )
        self.choice_correct = Choice.objects.create(
            question=self.question, text='4', is_correct=True
        )

    def test_role_based_access_control(self):
        self.client.login(username='student1', password='StrongPassword123!')
        resp = self.client.get(reverse('teacher_exam_list'))
        self.assertEqual(resp.status_code, 302)

        self.client.login(username='teacher2', password='StrongPassword123!')
        resp = self.client.get(
            reverse('teacher_exam_submissions', args=[self.exam.id])
        )
        self.assertEqual(resp.status_code, 404)

    def test_teacher_create_exam_and_export_csv(self):
        self.client.login(username='teacher1', password='StrongPassword123!')
        resp = self.client.post(
            reverse('teacher_exam_create'),
            {
                'title': 'Final Exam',
                'description': 'Comprehensive',
                'duration_minutes': 60,
                'pass_marks': 5,
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Exam.objects.filter(title='Final Exam').exists())

        Submission.objects.create(exam=self.exam, student=self.student, score=2)
        csv_resp = self.client.get(
            reverse('teacher_exam_export_csv', args=[self.exam.id])
        )
        self.assertEqual(csv_resp.status_code, 200)
        self.assertEqual(csv_resp['Content-Type'], 'text/csv')
        self.assertIn('student1,2,2,Yes', csv_resp.content.decode())

    def test_student_take_exam_and_prevent_duplicate(self):
        self.client.login(username='student1', password='StrongPassword123!')
        resp = self.client.post(
            reverse('student_exam_take', args=[self.exam.id]),
            {f'question_{self.question.id}': str(self.choice_correct.id)},
        )
        self.assertEqual(resp.status_code, 302)
        submission = Submission.objects.get(exam=self.exam, student=self.student)
        self.assertEqual(submission.score, 2)
        self.assertTrue(submission.passed())

        # Retake should redirect to results
        retake_resp = self.client.get(
            reverse('student_exam_take', args=[self.exam.id])
        )
        self.assertEqual(retake_resp.status_code, 302)

        # Other student cannot view this submission
        self.client.login(username='student2', password='StrongPassword123!')
        forbidden_resp = self.client.get(
            reverse('student_submission_detail', args=[submission.id])
        )
        self.assertEqual(forbidden_resp.status_code, 404)

    def test_invalid_choice_submission_ignored(self):
        other_exam = Exam.objects.create(
            title='Other Exam', description='Other', teacher=self.teacher
        )
        other_q = Question.objects.create(exam=other_exam, text='Q2', marks=5)
        other_choice = Choice.objects.create(
            question=other_q, text='Right', is_correct=True
        )

        self.client.login(username='student1', password='StrongPassword123!')
        resp = self.client.post(
            reverse('student_exam_take', args=[self.exam.id]),
            {f'question_{self.question.id}': str(other_choice.id)},
        )
        self.assertEqual(resp.status_code, 302)
        submission = Submission.objects.get(exam=self.exam, student=self.student)
        self.assertEqual(submission.score, 0)

    def test_exam_schedule_enforcement(self):
        now = timezone.now()
        self.exam.start_time = now + timedelta(hours=1)
        self.exam.save()

        self.client.login(username='student1', password='StrongPassword123!')
        resp = self.client.get(reverse('student_exam_take', args=[self.exam.id]))
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Submission.objects.count(), 0)

        self.exam.start_time = now - timedelta(hours=2)
        self.exam.end_time = now - timedelta(hours=1)
        self.exam.save()
        resp = self.client.get(reverse('student_exam_take', args=[self.exam.id]))
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Submission.objects.count(), 0)

    def test_api_endpoints(self):
        self.client.login(username='student1', password='StrongPassword123!')
        list_resp = self.client.get(reverse('api_exam_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(len(list_resp.json()['exams']), 1)

        detail_resp = self.client.get(
            reverse('api_exam_detail', args=[self.exam.id])
        )
        self.assertEqual(detail_resp.status_code, 200)
        self.assertEqual(detail_resp.json()['title'], 'Midterm Exam')
