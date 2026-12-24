import random
import string
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class LearningModule(models.Model):
    """Structured cybersecurity learning topic."""

    slug = models.SlugField(unique=True, max_length=80)
    title = models.CharField(max_length=120)
    subtitle = models.CharField(max_length=220)
    short_description = models.TextField()
    icon_name = models.CharField(max_length=40, default="shield")
    reading_minutes = models.PositiveSmallIntegerField(default=5)
    order = models.PositiveSmallIntegerField(default=0)
    overview = models.TextField()
    key_concepts = models.JSONField(default=list)
    red_flags = models.JSONField(default=list)
    real_world_example = models.JSONField(default=dict)
    protective_steps = models.JSONField(default=list)
    quick_check = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return self.title


class LessonProgress(models.Model):
    """Tracks module completion for authenticated users."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lesson_progress",
    )
    module = models.ForeignKey(
        LearningModule,
        on_delete=models.CASCADE,
        related_name="progress_records",
    )
    completed = models.BooleanField(default=True)
    completed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("user", "module")
        ordering = ["-completed_at"]

    def __str__(self) -> str:
        return f"{self.user.username} — {self.module.title}"


class AnalysisLog(models.Model):
    """Persisted scam message analysis result."""

    class RiskLevel(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    class Channel(models.TextChoices):
        AUTO = "auto", "Auto-detect"
        SMS = "sms", "SMS / WhatsApp"
        EMAIL = "email", "Email"
        CALL = "call", "Call Transcript"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="analysis_logs",
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    channel = models.CharField(
        max_length=20,
        choices=Channel.choices,
        default=Channel.AUTO,
    )
    message_text = models.TextField()
    message_preview = models.CharField(max_length=160)
    risk_level = models.CharField(max_length=12, choices=RiskLevel.choices)
    risk_score = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=80)
    indicators = models.JSONField(default=list)
    explanation = models.TextField()
    recommendations = models.JSONField(default=list)
    urls_found = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.get_risk_level_display()} ({self.risk_score}) — {self.category}"


class QuizQuestion(models.Model):
    """Multiple-choice question for the CyberSafe awareness quiz."""

    module = models.ForeignKey(
        LearningModule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quiz_questions",
    )
    order = models.PositiveSmallIntegerField(default=0)
    topic_label = models.CharField(max_length=60, default="General Safety")
    prompt = models.TextField()
    options = models.JSONField(default=list)
    correct_index = models.PositiveSmallIntegerField()
    explanation = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return f"Q{self.order}: {self.prompt[:60]}"


class QuizAttempt(models.Model):
    """Server-scored quiz submission."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="quiz_attempts",
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    score = models.PositiveSmallIntegerField()
    total_questions = models.PositiveSmallIntegerField()
    percentage = models.PositiveSmallIntegerField()
    passed = models.BooleanField(default=False)
    answers = models.JSONField(default=dict)
    review_items = models.JSONField(default=list)
    completed_modules_snapshot = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        owner = self.user.username if self.user else "Guest"
        return f"{owner}: {self.score}/{self.total_questions} ({self.percentage}%)"


def _generate_certificate_code() -> str:
    year = timezone.now().year
    alphabet = string.ascii_uppercase + string.digits
    token = "".join(random.choices(alphabet, k=6))
    return f"CS-{year}-{token}"


class Certificate(models.Model):
    """Verifiable downloadable PDF certificate issued for passing the quiz."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    certificate_code = models.CharField(
        max_length=24,
        unique=True,
        default=_generate_certificate_code,
        editable=False,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="certificates",
    )
    attempt = models.OneToOneField(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name="certificate",
    )
    recipient_name = models.CharField(max_length=120)
    course_title = models.CharField(
        max_length=160,
        default="Cyber Security Awareness — Phishing, Digital Arrest & Malicious Apps",
    )
    score_percentage = models.PositiveSmallIntegerField()
    issued_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-issued_at"]

    def __str__(self) -> str:
        return f"{self.certificate_code} — {self.recipient_name}"


class ContactMessage(models.Model):
    """Persisted inquiry submitted via the Contact page."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=160)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.subject} — {self.email}"
