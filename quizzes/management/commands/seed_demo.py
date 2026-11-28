from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from quizzes.services import create_quiz

DEMO_QUIZZES = [
    {
        "title": "Основы Python",
        "description": "Проверь, как хорошо ты знаешь базовый синтаксис Python.",
        "time_limit": 180,
        "questions": [
            {"text": "Какой тип данных у значения 3.14?",
             "options": ["int", "float", "str", "bool"], "correct": 1},
            {"text": "Что выведет print(len('Привет'))?",
             "options": ["5", "6", "7", "Ошибку"], "correct": 1},
            {"text": "Как создать пустой словарь?",
             "options": ["[]", "()", "{}", "set()"], "correct": 2},
            {"text": "Какое ключевое слово объявляет функцию?",
             "options": ["func", "function", "def", "lambda"], "correct": 2},
            {"text": "Чему равно 7 // 2?",
             "options": ["3.5", "3", "4", "1"], "correct": 1},
        ],
    },
    {
        "title": "География мира",
        "description": "Столицы, реки и континенты.",
        "time_limit": 120,
        "questions": [
            {"text": "Столица Австралии?",
             "options": ["Сидней", "Мельбурн", "Канберра", "Перт"], "correct": 2},
            {"text": "Самая длинная река, целиком протекающая по России?",
             "options": ["Волга", "Обь", "Лена", "Енисей"], "correct": 2},
            {"text": "Сколько материков на Земле?",
             "options": ["5", "6", "7", "8"], "correct": 1},
            {"text": "Самое глубокое озеро в мире?",
             "options": ["Байкал", "Танганьика", "Каспийское море", "Виктория"], "correct": 0},
        ],
    },
    {
        "title": "Django: основы",
        "description": "Вопросы по фреймворку, на котором написан этот сайт.",
        "time_limit": 240,
        "questions": [
            {"text": "Какая команда создаёт файлы миграций?",
             "options": ["migrate", "makemigrations", "createmigrations", "syncdb"], "correct": 1},
            {"text": "В каком файле описываются модели приложения?",
             "options": ["views.py", "urls.py", "models.py", "admin.py"], "correct": 2},
            {"text": "Какой шаблонный тег защищает форму от CSRF-атак?",
             "options": ["{% csrf %}", "{% csrf_token %}", "{% secure %}", "{% token %}"], "correct": 1},
            {"text": "Архитектурный паттерн Django обычно называют...",
             "options": ["MVC", "MVP", "MVT", "MVVM"], "correct": 2},
        ],
    },
]


class Command(BaseCommand):
    help = "Создаёт демо-пользователей (demo, admin) и демо-тесты"

    def handle(self, *args, **options):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
            self.stdout.write("Создан суперпользователь admin / admin123")

        if User.objects.filter(username="demo").exists():
            self.stdout.write("Демо-данные уже есть — пропускаю.")
            return

        demo = User.objects.create_user("demo", password="demo123")
        for quiz in DEMO_QUIZZES:
            create_quiz(demo, **quiz)
        self.stdout.write(self.style.SUCCESS(
            f"Создан пользователь demo / demo123 и {len(DEMO_QUIZZES)} теста."))
