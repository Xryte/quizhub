# QuizHub — сервис викторин и тестов

Учебный веб-проект на **Python 3.12 + Django 5.2**. Локально работает с SQLite,
в Docker — с **PostgreSQL** (gunicorn + whitenoise).

## Возможности
- Регистрация, вход и выход (встроенная авторизация Django)
- Каталог тестов с поиском
- Конструктор тестов: любое число вопросов, от 2 до 6 вариантов ответа (JavaScript)
- Прохождение теста **на время**: таймер на странице + проверка времени на сервере
- Результат с разбором ответов
- Общий рейтинг игроков и топ-10 по каждому тесту
- Профиль: свои тесты, история попыток, статистика
- Админ-панель Django (`/admin/`) для управления тестами и попытками
- Автотесты (`python manage.py test`)

Демо-аккаунты (создаются командой `seed_demo`):
| Логин | Пароль   | Роль                  |
|-------|----------|-----------------------|
| demo  | demo123  | обычный пользователь  |
| admin | admin123 | администратор         |

---

## Вариант 1. Запуск через Docker (рекомендуется)

Нужен установленный [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
docker compose up --build
```

Сайт: http://localhost:8000, админка: http://localhost:8000/admin/

При старте контейнер сам применяет миграции, собирает статику и загружает демо-данные.

Полезные команды:
```bash
docker compose exec web python manage.py test            # автотесты
docker compose exec web python manage.py createsuperuser # свой админ
docker compose down        # остановить
docker compose down -v     # остановить и удалить базу
```

Настройки (пароль БД, секретный ключ) можно поменять: скопируйте `.env.example` в `.env`.

## Вариант 2. Запуск в PyCharm без Docker

1. `File → Open…` → папка `quiz_django`.
2. `Settings → Project → Python Interpreter → Add Interpreter → Virtualenv`.
3. В терминале PyCharm:
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_demo
   python manage.py runserver
   ```
4. Открыть http://127.0.0.1:8000

Чтобы запускать кнопкой ▶: `Run → Edit Configurations → + → Python`,
script: `manage.py`, parameters: `runserver`.

> В PyCharm Professional можно запускать и через Docker: `Settings → Build → Docker`,
> затем правой кнопкой по `docker-compose.yml` → **Run**.

---

## Структура проекта
```
quiz_django/
├── config/                 # настройки проекта (settings, urls, wsgi)
├── accounts/               # регистрация и вход
├── quizzes/                # основное приложение
│   ├── models.py           # модели БД
│   ├── views.py            # обработчики страниц
│   ├── services.py         # логика конструктора тестов
│   ├── urls.py
│   ├── admin.py            # настройка админки
│   ├── tests.py            # автотесты
│   ├── migrations/
│   ├── templatetags/       # фильтр mmss (секунды -> 2:05)
│   └── management/commands/seed_demo.py
├── templates/              # HTML-шаблоны (Bootstrap 5)
├── static/                 # CSS и JS (таймер, конструктор)
├── Dockerfile
├── docker-compose.yml      # web (Django) + db (PostgreSQL)
├── entrypoint.sh
└── requirements.txt
```

## Модели (база данных)
| Модель     | Назначение                                        |
|------------|---------------------------------------------------|
| `User`     | пользователь (встроенная модель Django)           |
| `Quiz`     | тест: название, описание, лимит времени, автор    |
| `Question` | вопрос теста                                      |
| `Option`   | вариант ответа (`is_correct` — правильный)        |
| `Attempt`  | попытка: баллы, время, «время вышло»              |
| `Answer`   | выбранный вариант в попытке                       |

Связи: `User 1—N Quiz 1—N Question 1—N Option`, `User 1—N Attempt 1—N Answer`.
