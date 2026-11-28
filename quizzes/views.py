import time

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Max, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Answer, Attempt, Quiz
from .services import create_quiz, parse_quiz_form, raw_questions

TIME_GRACE = 5


def quizzes_with_stats():
    return Quiz.objects.select_related("author").annotate(
        q_count=Count("questions", distinct=True),
        plays=Count("attempts", distinct=True),
    )


def index(request):
    search = request.GET.get("q", "").strip()
    quizzes = quizzes_with_stats()
    if search:
        quizzes = quizzes.filter(Q(title__icontains=search) | Q(description__icontains=search))
    return render(request, "quizzes/index.html", {"quizzes": quizzes, "search": search})


def quiz_detail(request, pk):
    quiz = get_object_or_404(quizzes_with_stats(), pk=pk)
    best = {}
    for attempt in quiz.attempts.select_related("user").order_by("-score", "duration_sec", "finished_at"):
        best.setdefault(attempt.user_id, attempt)
    top = list(best.values())[:10]
    return render(request, "quizzes/quiz_detail.html", {"quiz": quiz, "top": top})


@login_required
def quiz_create(request):
    if request.method == "POST":
        data, error = parse_quiz_form(request.POST)
        if error:
            messages.error(request, error)
            return render(request, "quizzes/quiz_create.html",
                          {"form": request.POST, "draft": raw_questions(request.POST)}, status=400)
        quiz = create_quiz(request.user, **data)
        messages.success(request, "Тест создан!")
        return redirect("quiz_detail", pk=quiz.pk)
    return render(request, "quizzes/quiz_create.html", {"form": {}, "draft": []})


@login_required
@require_POST
def quiz_delete(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    if quiz.author_id != request.user.id:
        raise PermissionDenied
    quiz.delete()
    messages.info(request, "Тест удалён.")
    return redirect("profile")


@login_required
def quiz_play(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = list(quiz.questions.prefetch_related("options"))
    if not questions:
        messages.warning(request, "В этом тесте нет вопросов.")
        return redirect("quiz_detail", pk=pk)
    request.session[f"start_{quiz.pk}"] = time.time()
    return render(request, "quizzes/quiz_play.html", {"quiz": quiz, "questions": questions})


@login_required
@require_POST
def quiz_submit(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    started = request.session.pop(f"start_{quiz.pk}", None)
    if started is None:
        messages.warning(request, "Попытка не найдена — начните тест заново.")
        return redirect("quiz_detail", pk=pk)

    duration = int(time.time() - started)
    timed_out = duration > quiz.time_limit + TIME_GRACE
    questions = list(quiz.questions.prefetch_related("options"))

    score, chosen = 0, []
    for question in questions:
        raw = request.POST.get(f"q{question.pk}", "")
        option = None
        if raw.isdigit() and not timed_out:
            option = next((o for o in question.options.all() if o.pk == int(raw)), None)
        if option and option.is_correct:
            score += 1
        chosen.append(Answer(question=question, option=option))

    with transaction.atomic():
        attempt = Attempt.objects.create(
            user=request.user, quiz=quiz, score=score, total=len(questions),
            duration_sec=min(duration, quiz.time_limit), timed_out=timed_out)
        for answer in chosen:
            answer.attempt = attempt
        Answer.objects.bulk_create(chosen)
    return redirect("result", pk=attempt.pk)


@login_required
def result(request, pk):
    attempt = get_object_or_404(Attempt.objects.select_related("quiz"), pk=pk)
    if attempt.user_id != request.user.id:
        raise PermissionDenied
    chosen = {a.question_id: a.option_id for a in attempt.answers.all()}
    review = [{"question": q, "chosen": chosen.get(q.pk)}
              for q in attempt.quiz.questions.prefetch_related("options")]
    return render(request, "quizzes/result.html", {"attempt": attempt, "review": review})


def leaderboard(request):
    best = (Attempt.objects.order_by()
            .values("user_id", "user__username", "quiz_id")
            .annotate(best=Max("score")))
    players = {}
    for row in best:
        p = players.setdefault(row["user_id"], {
            "username": row["user__username"], "points": 0, "quizzes_done": 0})
        p["points"] += row["best"]
        p["quizzes_done"] += 1
    rows = sorted(players.values(),
                  key=lambda p: (-p["points"], -p["quizzes_done"], p["username"]))[:50]
    return render(request, "quizzes/leaderboard.html", {"rows": rows})


@login_required
def profile(request):
    my_quizzes = request.user.quizzes.annotate(plays=Count("attempts"))
    attempts = request.user.attempts.select_related("quiz")[:20]
    stats = request.user.attempts.aggregate(
        cnt=Count("id"), correct=Sum("score"), total=Sum("total"))
    correct, total = stats["correct"] or 0, stats["total"] or 0
    return render(request, "quizzes/profile.html", {
        "my_quizzes": my_quizzes,
        "attempts": attempts,
        "stats": {"cnt": stats["cnt"], "correct": correct,
                  "accuracy": round(100 * correct / total) if total else 0},
    })
