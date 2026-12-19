from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class UserAuthAndRoleTests(TestCase):
    def test_valid_student_registration_and_role_escalation_blocked(self):
        resp = self.client.post(
            reverse('register'),
            {
                'username': 'newstudent',
                'password1': 'StrongPassword123!',
                'password2': 'StrongPassword123!',
                'role': 'student',
                'is_admin': 'True',
                'is_superuser': 'True',
            },
        )
        self.assertEqual(resp.status_code, 302)
        user = User.objects.get(username='newstudent')
        self.assertTrue(user.is_student)
        self.assertFalse(user.is_teacher)
        self.assertFalse(user.is_admin)
        self.assertFalse(user.is_superuser)

    def test_invalid_role_registration_rejected(self):
        resp = self.client.post(
            reverse('register'),
            {
                'username': 'baduser',
                'password1': 'StrongPassword123!',
                'password2': 'StrongPassword123!',
                'role': 'admin',
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='baduser').exists())

    def test_logout_requires_post(self):
        User.objects.create_user(
            username='u1', password='StrongPassword123!', is_student=True
        )
        self.client.login(username='u1', password='StrongPassword123!')
        get_resp = self.client.get(reverse('logout'))
        self.assertEqual(get_resp.status_code, 405)
        post_resp = self.client.post(reverse('logout'))
        self.assertEqual(post_resp.status_code, 302)
