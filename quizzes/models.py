from django.conf import settings
from django.db import models


class Quiz(models.Model):
    title = models.CharField("Название", max_length=100)
    description = models.TextField("Описание", max_length=500, blank=True)
    time_limit = models.PositiveIntegerField("Лимит времени, сек", default=300)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                               related_name="quizzes", verbose_name="Автор")
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "Тест"
        verbose_name_plural = "Тесты"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE,
                             related_name="questions", verbose_name="Тест")
    text = models.CharField("Текст вопроса", max_length=300)
    position = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ["position", "id"]

    def __str__(self):
        return self.text


class Option(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE,
                                 related_name="options", verbose_name="Вопрос")
    text = models.CharField("Вариант ответа", max_length=200)
    is_correct = models.BooleanField("Правильный", default=False)

    class Meta:
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответа"
        ordering = ["id"]

    def __str__(self):
        return self.text


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="attempts", verbose_name="Игрок")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE,
                             related_name="attempts", verbose_name="Тест")
    score = models.PositiveIntegerField("Правильных ответов")
    total = models.PositiveIntegerField("Всего вопросов")
    duration_sec = models.PositiveIntegerField("Время, сек")
    timed_out = models.BooleanField("Время вышло", default=False)
    finished_at = models.DateTimeField("Завершён", auto_now_add=True)

    class Meta:
        verbose_name = "Попытка"
        verbose_name_plural = "Попытки"
        ordering = ["-finished_at"]

    def __str__(self):
        return f"{self.user} — {self.quiz}: {self.score}/{self.total}"

    @property
    def percent(self):
        return round(100 * self.score / self.total) if self.total else 0


class Answer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE,
                                related_name="answers", verbose_name="Попытка")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос")
    option = models.ForeignKey(Option, on_delete=models.CASCADE, null=True, blank=True,
                               verbose_name="Выбранный вариант")

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
