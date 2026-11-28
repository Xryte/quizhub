from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Attempt, Option, Quiz
from .services import parse_quiz_form


class ParseFormTests(TestCase):
    def test_requires_correct_answer(self):
        data, error = parse_quiz_form({"title": "T", "time_limit": "2",
                                       "q-0-text": "Q", "q-0-opt-0": "a", "q-0-opt-1": "b"})
        self.assertIsNone(data)
        self.assertIn("правильный", error)

    def test_empty_options_are_dropped(self):
        data, error = parse_quiz_form({
            "title": "T", "time_limit": "2",
            "q-0-text": "2+2?", "q-0-opt-0": "3", "q-0-opt-1": "", "q-0-opt-2": "4",
            "q-0-correct": "2"})
        self.assertIsNone(error)
        self.assertEqual(data["questions"][0]["options"], ["3", "4"])
        self.assertEqual(data["questions"][0]["correct"], 1)
        self.assertEqual(data["time_limit"], 120)


class QuizFlowTests(TestCase):
    def setUp(self):
        call_command("seed_demo", stdout=StringIO())
        self.user = User.objects.create_user("ivan", password="secret-pass-1")

    def test_index_lists_demo_quizzes(self):
        response = self.client.get(reverse("index"))
        self.assertContains(response, "Основы Python")

    def test_play_requires_login(self):
        quiz = Quiz.objects.first()
        response = self.client.get(reverse("quiz_play", args=[quiz.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_register(self):
        response = self.client.post(reverse("register"), {
            "username": "petr", "password1": "Strong-pass-42", "password2": "Strong-pass-42"})
        self.assertRedirects(response, reverse("index"))
        self.assertTrue(User.objects.filter(username="petr").exists())

    def test_create_play_and_score(self):
        self.client.login(username="ivan", password="secret-pass-1")
        response = self.client.post(reverse("quiz_create"), {
            "title": "Мой тест", "time_limit": "2",
            "q-0-text": "2+2?", "q-0-opt-0": "3", "q-0-opt-1": "4", "q-0-correct": "1",
            "q-1-text": "Небо?", "q-1-opt-0": "синее", "q-1-opt-1": "зелёное", "q-1-correct": "0",
        })
        quiz = Quiz.objects.get(title="Мой тест")
        self.assertRedirects(response, reverse("quiz_detail", args=[quiz.pk]))

        self.client.get(reverse("quiz_play", args=[quiz.pk]))
        answers = {f"q{o.question_id}": o.pk
                   for o in Option.objects.filter(question__quiz=quiz, is_correct=True)}
        response = self.client.post(reverse("quiz_submit", args=[quiz.pk]), answers)
        attempt = Attempt.objects.get(user=self.user, quiz=quiz)
        self.assertRedirects(response, reverse("result", args=[attempt.pk]))
        self.assertEqual((attempt.score, attempt.total), (2, 2))

        self.assertContains(self.client.get(reverse("leaderboard")), "ivan")
        self.assertEqual(self.client.get(reverse("profile")).status_code, 200)

    def test_submit_without_start_is_rejected(self):
        self.client.login(username="ivan", password="secret-pass-1")
        quiz = Quiz.objects.first()
        self.client.post(reverse("quiz_submit", args=[quiz.pk]), {})
        self.assertFalse(Attempt.objects.exists())

    def test_cannot_delete_foreign_quiz(self):
        self.client.login(username="ivan", password="secret-pass-1")
        quiz = Quiz.objects.first()
        response = self.client.post(reverse("quiz_delete", args=[quiz.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Quiz.objects.filter(pk=quiz.pk).exists())

    def test_cannot_view_foreign_result(self):
        quiz = Quiz.objects.first()
        demo = User.objects.get(username="demo")
        attempt = Attempt.objects.create(user=demo, quiz=quiz, score=1, total=5, duration_sec=10)
        self.client.login(username="ivan", password="secret-pass-1")
        response = self.client.get(reverse("result", args=[attempt.pk]))
        self.assertEqual(response.status_code, 403)
