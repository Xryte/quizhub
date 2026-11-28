from django.contrib import admin

from .models import Answer, Attempt, Option, Question, Quiz


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0
    show_change_link = True


class OptionInline(admin.TabularInline):
    model = Option
    extra = 0


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "time_limit", "created_at")
    list_filter = ("author",)
    search_fields = ("title", "description")
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "quiz", "position")
    list_filter = ("quiz",)
    inlines = [OptionInline]


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    readonly_fields = ("question", "option")
    can_delete = False


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "quiz", "score", "total", "duration_sec", "timed_out", "finished_at")
    list_filter = ("quiz", "timed_out")
    inlines = [AnswerInline]
