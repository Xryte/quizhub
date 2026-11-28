from django.db import transaction

from .models import Option, Question, Quiz

MAX_TITLE, MAX_QUESTION, MAX_OPTION = 100, 300, 200


def raw_questions(form):
    draft, i = [], 0
    while f"q-{i}-text" in form:
        opts, j = [], 0
        while f"q-{i}-opt-{j}" in form:
            opts.append(form.get(f"q-{i}-opt-{j}", ""))
            j += 1
        correct = form.get(f"q-{i}-correct")
        draft.append({"text": form.get(f"q-{i}-text", ""), "options": opts,
                      "correct": int(correct) if correct and correct.isdigit() else None})
        i += 1
    return draft


def parse_quiz_form(form):
    title = form.get("title", "").strip()
    description = form.get("description", "").strip()[:500]
    try:
        minutes = int(form.get("time_limit", "5"))
    except ValueError:
        minutes = 0
    if not title:
        return None, "Укажите название теста."
    if len(title) > MAX_TITLE:
        return None, f"Название — не длиннее {MAX_TITLE} символов."
    if not 1 <= minutes <= 120:
        return None, "Лимит времени: от 1 до 120 минут."

    questions = []
    for item in raw_questions(form):
        text = item["text"].strip()
        options = [o.strip() for o in item["options"]]
        correct = item["correct"]
        if not text and not any(options):
            continue
        n = len(questions) + 1
        if not text:
            return None, f"Вопрос {n}: введите текст вопроса."
        if len(text) > MAX_QUESTION:
            return None, f"Вопрос {n}: текст не длиннее {MAX_QUESTION} символов."
        if correct is None or correct >= len(options):
            return None, f"Вопрос {n}: отметьте правильный ответ."
        if not options[correct]:
            return None, f"Вопрос {n}: правильный вариант не может быть пустым."
        if any(len(o) > MAX_OPTION for o in options):
            return None, f"Вопрос {n}: вариант ответа не длиннее {MAX_OPTION} символов."
        filled = [(k, o) for k, o in enumerate(options) if o]
        if len(filled) < 2:
            return None, f"Вопрос {n}: нужно минимум 2 варианта ответа."
        questions.append({
            "text": text,
            "options": [o for _, o in filled],
            "correct": [k for k, _ in filled].index(correct),
        })

    if not questions:
        return None, "Добавьте хотя бы один вопрос."
    return {"title": title, "description": description,
            "time_limit": minutes * 60, "questions": questions}, None


@transaction.atomic
def create_quiz(author, title, description, time_limit, questions):
    quiz = Quiz.objects.create(author=author, title=title,
                               description=description, time_limit=time_limit)
    for pos, q in enumerate(questions):
        question = Question.objects.create(quiz=quiz, text=q["text"], position=pos)
        Option.objects.bulk_create([
            Option(question=question, text=text, is_correct=(i == q["correct"]))
            for i, text in enumerate(q["options"])
        ])
    return quiz
