from django.contrib import admin

from .models import (
    AnalysisLog,
    Certificate,
    ContactMessage,
    LearningModule,
    LessonProgress,
    QuizAttempt,
    QuizQuestion,
)


@admin.register(LearningModule)
class LearningModuleAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "slug", "reading_minutes", "updated_at")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "module", "completed", "completed_at")
    list_filter = ("completed", "module")


@admin.register(AnalysisLog)
class AnalysisLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "risk_level", "risk_score", "category", "channel", "user")
    list_filter = ("risk_level", "channel", "category")
    search_fields = ("message_text", "category")
    readonly_fields = ("created_at",)


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ("order", "topic_label", "prompt_short", "is_active")
    list_filter = ("topic_label", "is_active")

    @admin.display(description="Question")
    def prompt_short(self, obj: QuizQuestion) -> str:
        return obj.prompt[:75]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "score", "total_questions", "percentage", "passed")
    list_filter = ("passed",)
    readonly_fields = ("id", "created_at")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("certificate_code", "recipient_name", "score_percentage", "issued_at")
    search_fields = ("certificate_code", "recipient_name")
    readonly_fields = ("id", "certificate_code", "issued_at")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("created_at", "subject", "name", "email")
    search_fields = ("subject", "name", "email", "message")
    readonly_fields = ("created_at",)
