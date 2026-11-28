import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Quiz",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=100, verbose_name="Название")),
                ("description", models.TextField(blank=True, max_length=500, verbose_name="Описание")),
                ("time_limit", models.PositiveIntegerField(default=300, verbose_name="Лимит времени, сек")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Создан")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="quizzes",
                                             to=settings.AUTH_USER_MODEL, verbose_name="Автор")),
            ],
            options={
                "verbose_name": "Тест",
                "verbose_name_plural": "Тесты",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="Question",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.CharField(max_length=300, verbose_name="Текст вопроса")),
                ("position", models.PositiveIntegerField(default=0, verbose_name="Порядок")),
                ("quiz", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="questions",
                                           to="quizzes.quiz", verbose_name="Тест")),
            ],
            options={
                "verbose_name": "Вопрос",
                "verbose_name_plural": "Вопросы",
                "ordering": ["position", "id"],
            },
        ),
        migrations.CreateModel(
            name="Option",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.CharField(max_length=200, verbose_name="Вариант ответа")),
                ("is_correct", models.BooleanField(default=False, verbose_name="Правильный")),
                ("question", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="options",
                                               to="quizzes.question", verbose_name="Вопрос")),
            ],
            options={
                "verbose_name": "Вариант ответа",
                "verbose_name_plural": "Варианты ответа",
                "ordering": ["id"],
            },
        ),
        migrations.CreateModel(
            name="Attempt",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("score", models.PositiveIntegerField(verbose_name="Правильных ответов")),
                ("total", models.PositiveIntegerField(verbose_name="Всего вопросов")),
                ("duration_sec", models.PositiveIntegerField(verbose_name="Время, сек")),
                ("timed_out", models.BooleanField(default=False, verbose_name="Время вышло")),
                ("finished_at", models.DateTimeField(auto_now_add=True, verbose_name="Завершён")),
                ("quiz", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="attempts",
                                           to="quizzes.quiz", verbose_name="Тест")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="attempts",
                                           to=settings.AUTH_USER_MODEL, verbose_name="Игрок")),
            ],
            options={
                "verbose_name": "Попытка",
                "verbose_name_plural": "Попытки",
                "ordering": ["-finished_at"],
            },
        ),
        migrations.CreateModel(
            name="Answer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("attempt", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="answers",
                                              to="quizzes.attempt", verbose_name="Попытка")),
                ("question", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                               to="quizzes.question", verbose_name="Вопрос")),
                ("option", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE,
                                             to="quizzes.option", verbose_name="Выбранный вариант")),
            ],
            options={
                "verbose_name": "Ответ",
                "verbose_name_plural": "Ответы",
            },
        ),
    ]
