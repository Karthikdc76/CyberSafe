"""Views and JSON API endpoints for CyberSafe."""

from __future__ import annotations

import json
import uuid

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import FileResponse, Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .analyzer_engine import analyze_message
from .certificates import generate_certificate_pdf
from .forms import CertificateNameForm, ContactForm, StyledLoginForm, StyledRegisterForm
from .models import (
    AnalysisLog,
    Certificate,
    LearningModule,
    LessonProgress,
    QuizAttempt,
    QuizQuestion,
)

GUEST_MODULES_SESSION_KEY = "cybersafe_completed_modules"

SAMPLE_MESSAGES = [
    {
        "label": "Phishing SMS",
        "channel": "sms",
        "text": (
            "URGENT: Your SBI KYC has expired today! Your account will be blocked within 2 hours. "
            "Verify your PAN and OTP immediately at http://sbi-kyc-verify.xyz/update or call 9876543210."
        ),
    },
    {
        "label": "Digital Arrest Call",
        "channel": "call",
        "text": (
            "This is Inspector Verma calling from Mumbai Cyber Crime Cell and CBI. An illegal parcel "
            "with drugs linked to your Aadhaar was seized by customs. A non-bailable arrest warrant is active. "
            "You are under digital arrest. Stay on WhatsApp video call, do not inform family, and transfer "
            "Rs. 2,50,000 to the RBI safe verification account immediately."
        ),
    },
    {
        "label": "Malicious APK",
        "channel": "sms",
        "text": (
            "Pending traffic fine! Install the attached RTO_Challan_2026.apk to view your receipt. "
            "Enable unknown sources, bypass Play Protect warning, and allow SMS and Accessibility permissions."
        ),
    },
]


def _ensure_session_key(request: HttpRequest) -> str:
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key or ""


def _get_completed_module_slugs(request: HttpRequest) -> set[str]:
    if request.user.is_authenticated:
        return set(
            LessonProgress.objects.filter(user=request.user, completed=True).values_list(
                "module__slug", flat=True
            )
        )
    return set(request.session.get(GUEST_MODULES_SESSION_KEY, []))


def _sync_guest_progress_to_user(request: HttpRequest, user) -> None:
    guest_slugs = request.session.get(GUEST_MODULES_SESSION_KEY, [])
    if not guest_slugs:
        return
    modules = LearningModule.objects.filter(slug__in=guest_slugs)
    for module in modules:
        LessonProgress.objects.update_or_create(
            user=user,
            module=module,
            defaults={"completed": True, "completed_at": timezone.now()},
        )
    request.session.pop(GUEST_MODULES_SESSION_KEY, None)


def _display_name_for_user(user) -> str:
    full = user.get_full_name().strip()
    return full or user.username


def _get_latest_passed_certificate(request: HttpRequest):
    if request.user.is_authenticated:
        return Certificate.objects.filter(user=request.user).order_by("-issued_at").first()
    session_key = request.session.session_key
    if session_key:
        return (
            Certificate.objects.filter(attempt__session_key=session_key)
            .order_by("-issued_at")
            .first()
        )
    return None


def _get_modules_with_status(request: HttpRequest) -> tuple[list[dict], int, int]:
    completed_slugs = _get_completed_module_slugs(request)
    modules = list(LearningModule.objects.all())
    items = [
        {"module": module, "completed": module.slug in completed_slugs}
        for module in modules
    ]
    completed_count = sum(1 for item in items if item["completed"])
    return items, completed_count, len(items)


def _get_user_can_access_attempt(request: HttpRequest, attempt: QuizAttempt) -> bool:
    if request.user.is_staff:
        return True
    if attempt.user_id is not None:
        return request.user.is_authenticated and attempt.user_id == request.user.id
    return bool(request.session.session_key and attempt.session_key == request.session.session_key)


# --- Public Pages ---


@require_GET
@ensure_csrf_cookie
def home_view(request: HttpRequest) -> HttpResponse:
    module_items, completed_count, total_modules = _get_modules_with_status(request)
    latest_certificate = _get_latest_passed_certificate(request)
    quiz_count = QuizQuestion.objects.filter(is_active=True).count()
    return render(
        request,
        "home.html",
        {
            "active_nav": "home",
            "module_items": module_items,
            "completed_count": completed_count,
            "total_modules": total_modules,
            "latest_certificate": latest_certificate,
            "quiz_count": quiz_count,
            "pass_percentage": settings.QUIZ_PASS_PERCENTAGE,
            "sample_messages": SAMPLE_MESSAGES,
        },
    )


@require_GET
def awareness_view(request: HttpRequest) -> HttpResponse:
    module_items, completed_count, total_modules = _get_modules_with_status(request)
    return render(
        request,
        "awareness.html",
        {
            "active_nav": "awareness",
            "module_items": module_items,
            "completed_count": completed_count,
            "total_modules": total_modules,
        },
    )


@require_GET
@ensure_csrf_cookie
def analyzer_page_view(request: HttpRequest) -> HttpResponse:
    recent_analyses = []
    if request.user.is_authenticated:
        recent_analyses = list(AnalysisLog.objects.filter(user=request.user)[:12])
    return render(
        request,
        "analyzer.html",
        {
            "active_nav": "analyzer",
            "sample_messages": SAMPLE_MESSAGES,
            "recent_analyses": recent_analyses,
        },
    )


@require_GET
def learning_list_view(request: HttpRequest) -> HttpResponse:
    module_items, completed_count, total_modules = _get_modules_with_status(request)
    progress_percent = round((completed_count / total_modules) * 100) if total_modules else 0
    latest_certificate = _get_latest_passed_certificate(request)
    return render(
        request,
        "learning_list.html",
        {
            "active_nav": "learning",
            "module_items": module_items,
            "completed_count": completed_count,
            "total_modules": total_modules,
            "progress_percent": progress_percent,
            "latest_certificate": latest_certificate,
            "pass_percentage": settings.QUIZ_PASS_PERCENTAGE,
        },
    )


@require_GET
def learning_detail_view(request: HttpRequest, slug: str) -> HttpResponse:
    module = get_object_or_404(LearningModule, slug=slug)
    completed_slugs = _get_completed_module_slugs(request)
    all_modules = list(LearningModule.objects.all())
    current_index = next((idx for idx, m in enumerate(all_modules) if m.slug == slug), 0)
    prev_module = all_modules[current_index - 1] if current_index > 0 else None
    next_module = all_modules[current_index + 1] if current_index < len(all_modules) - 1 else None

    return render(
        request,
        "learning_detail.html",
        {
            "active_nav": "learning",
            "module": module,
            "is_completed": module.slug in completed_slugs,
            "completed_count": len(completed_slugs),
            "total_modules": len(all_modules),
            "prev_module": prev_module,
            "next_module": next_module,
            "module_number": current_index + 1,
        },
    )


@require_POST
def learning_complete_view(request: HttpRequest, slug: str) -> HttpResponse:
    module = get_object_or_404(LearningModule, slug=slug)
    if request.user.is_authenticated:
        progress, created = LessonProgress.objects.get_or_create(
            user=request.user,
            module=module,
            defaults={"completed": True, "completed_at": timezone.now()},
        )
        if not created:
            progress.completed = not progress.completed
            progress.completed_at = timezone.now()
            progress.save(update_fields=["completed", "completed_at"])
        is_completed = progress.completed
    else:
        guest_slugs = set(request.session.get(GUEST_MODULES_SESSION_KEY, []))
        if slug in guest_slugs:
            guest_slugs.remove(slug)
            is_completed = False
        else:
            guest_slugs.add(slug)
            is_completed = True
        request.session[GUEST_MODULES_SESSION_KEY] = list(guest_slugs)
        request.session.modified = True

    completed_count = len(_get_completed_module_slugs(request))
    total_modules = LearningModule.objects.count()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest" or "application/json" in request.headers.get("Accept", ""):
        return JsonResponse(
            {
                "ok": True,
                "slug": slug,
                "completed": is_completed,
                "completed_count": completed_count,
                "total_modules": total_modules,
            }
        )

    if is_completed:
        messages.success(request, f"Marked '{module.title}' as completed.")
    else:
        messages.info(request, f"Marked '{module.title}' as incomplete.")
    return redirect("learning_detail", slug=slug)


# --- Quiz & Certificate Flow ---


@require_GET
def quiz_view(request: HttpRequest) -> HttpResponse:
    questions = list(QuizQuestion.objects.filter(is_active=True))
    completed_slugs = _get_completed_module_slugs(request)
    total_modules = LearningModule.objects.count()
    return render(
        request,
        "quiz.html",
        {
            "active_nav": "learning",
            "questions": questions,
            "question_count": len(questions),
            "pass_percentage": settings.QUIZ_PASS_PERCENTAGE,
            "completed_count": len(completed_slugs),
            "total_modules": total_modules,
        },
    )


def _score_and_persist_quiz(request: HttpRequest, answers_map: dict[str, int]) -> QuizAttempt:
    questions = list(QuizQuestion.objects.filter(is_active=True))
    if not questions:
        raise ValueError("Quiz questions are not configured yet.")

    correct = 0
    review_items = []
    normalized_answers = {}

    for q in questions:
        raw_choice = answers_map.get(str(q.id))
        selected_idx = int(raw_choice) if raw_choice is not None else -1
        normalized_answers[str(q.id)] = selected_idx
        is_correct = selected_idx == q.correct_index
        if is_correct:
            correct += 1
        selected_text = (
            q.options[selected_idx] if 0 <= selected_idx < len(q.options) else "No answer selected"
        )
        correct_text = (
            q.options[q.correct_index] if 0 <= q.correct_index < len(q.options) else ""
        )
        review_items.append(
            {
                "order": q.order,
                "topic_label": q.topic_label,
                "prompt": q.prompt,
                "selected_index": selected_idx,
                "selected_text": selected_text,
                "correct_index": q.correct_index,
                "correct_text": correct_text,
                "is_correct": is_correct,
                "explanation": q.explanation,
            }
        )

    total = len(questions)
    percentage = round((correct / total) * 100)
    passed = percentage >= settings.QUIZ_PASS_PERCENTAGE
    session_key = _ensure_session_key(request)
    completed_modules = len(_get_completed_module_slugs(request))

    attempt = QuizAttempt.objects.create(
        user=request.user if request.user.is_authenticated else None,
        session_key=session_key,
        score=correct,
        total_questions=total,
        percentage=percentage,
        passed=passed,
        answers=normalized_answers,
        review_items=review_items,
        completed_modules_snapshot=completed_modules,
    )

    if passed and request.user.is_authenticated:
        Certificate.objects.create(
            user=request.user,
            attempt=attempt,
            recipient_name=_display_name_for_user(request.user),
            score_percentage=percentage,
        )

    return attempt


@require_POST
def quiz_submit_view(request: HttpRequest) -> HttpResponse:
    questions = list(QuizQuestion.objects.filter(is_active=True))
    is_json = "application/json" in request.content_type

    if is_json:
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return JsonResponse({"error": "Invalid JSON payload."}, status=400)
        raw_answers = payload.get("answers", {})
        if not isinstance(raw_answers, dict):
            return JsonResponse({"error": "Answers must be an object mapping question IDs to options."}, status=400)
        answers_map: dict[str, int] = {}
        for q in questions:
            val = raw_answers.get(str(q.id))
            if val is None:
                continue
            try:
                idx = int(val)
            except (TypeError, ValueError):
                return JsonResponse({"error": "Invalid answer option value."}, status=400)
            if 0 <= idx < len(q.options):
                answers_map[str(q.id)] = idx
    else:
        answers_map = {}
        for q in questions:
            val = request.POST.get(f"question_{q.id}")
            if val is not None:
                try:
                    idx = int(val)
                except ValueError:
                    continue
                if 0 <= idx < len(q.options):
                    answers_map[str(q.id)] = idx

    if len(answers_map) < len(questions):
        missing = len(questions) - len(answers_map)
        msg = f"Please answer all questions before submitting ({missing} remaining)."
        if is_json:
            return JsonResponse({"error": msg}, status=400)
        messages.error(request, msg)
        return redirect("quiz")

    try:
        attempt = _score_and_persist_quiz(request, answers_map)
    except ValueError as exc:
        if is_json:
            return JsonResponse({"error": str(exc)}, status=503)
        messages.error(request, str(exc))
        return redirect("quiz")

    result_url = reverse("quiz_result", args=[attempt.id])
    if is_json:
        return JsonResponse({"ok": True, "attempt_id": str(attempt.id), "redirect_url": result_url})
    return redirect(result_url)


@require_GET
def quiz_result_view(request: HttpRequest, attempt_id: uuid.UUID) -> HttpResponse:
    attempt = get_object_or_404(QuizAttempt, id=attempt_id)
    if not _get_user_can_access_attempt(request, attempt):
        raise Http404("Quiz result not found.")

    certificate = getattr(attempt, "certificate", None)
    cert_form = CertificateNameForm(
        initial={"recipient_name": _display_name_for_user(request.user) if request.user.is_authenticated else ""}
    )
    total_modules = LearningModule.objects.count()
    completed_count = len(_get_completed_module_slugs(request))

    return render(
        request,
        "quiz_result.html",
        {
            "active_nav": "learning",
            "attempt": attempt,
            "certificate": certificate,
            "cert_form": cert_form,
            "pass_percentage": settings.QUIZ_PASS_PERCENTAGE,
            "completed_count": completed_count,
            "total_modules": total_modules,
            "course_completed": attempt.passed and completed_count >= total_modules,
        },
    )


@require_POST
def certificate_issue_view(request: HttpRequest, attempt_id: uuid.UUID) -> HttpResponse:
    attempt = get_object_or_404(QuizAttempt, id=attempt_id)
    if not _get_user_can_access_attempt(request, attempt):
        raise Http404("Quiz attempt not found.")
    if not attempt.passed:
        messages.error(request, f"A score of at least {settings.QUIZ_PASS_PERCENTAGE}% is required to earn a certificate.")
        return redirect("quiz_result", attempt_id=attempt.id)

    form = CertificateNameForm(request.POST)
    if not form.is_valid():
        messages.error(request, form.errors["recipient_name"][0])
        return redirect("quiz_result", attempt_id=attempt.id)

    recipient_name = form.cleaned_data["recipient_name"]
    existing = Certificate.objects.filter(attempt=attempt).first()
    if existing:
        existing.recipient_name = recipient_name
        existing.save(update_fields=["recipient_name"])
        cert = existing
    else:
        cert = Certificate.objects.create(
            user=request.user if request.user.is_authenticated else None,
            attempt=attempt,
            recipient_name=recipient_name,
            score_percentage=attempt.percentage,
        )

    messages.success(request, "Your CyberSafe certificate is ready to download.")
    return redirect("quiz_result", attempt_id=attempt.id)


@require_GET
def certificate_download_view(request: HttpRequest, certificate_id: uuid.UUID) -> HttpResponse:
    cert = get_object_or_404(Certificate, id=certificate_id)
    verify_url = request.build_absolute_uri(
        reverse("certificate_verify", args=[cert.certificate_code])
    )
    issued_str = timezone.localtime(cert.issued_at).strftime("%d %B %Y")
    pdf_buffer = generate_certificate_pdf(
        recipient_name=cert.recipient_name,
        course_title=cert.course_title,
        score_percentage=cert.score_percentage,
        certificate_code=cert.certificate_code,
        issued_date_str=issued_str,
        verification_url=verify_url,
    )
    filename = f"CyberSafe-Certificate-{cert.certificate_code}.pdf"
    return FileResponse(
        pdf_buffer,
        as_attachment=True,
        filename=filename,
        content_type="application/pdf",
    )


@require_GET
def certificate_verify_view(request: HttpRequest, certificate_code: str) -> HttpResponse:
    cert = Certificate.objects.filter(certificate_code__iexact=certificate_code.strip()).first()
    return render(
        request,
        "certificate_verify.html",
        {
            "active_nav": "learning",
            "certificate": cert,
            "lookup_code": certificate_code.strip(),
        },
    )


# --- JSON API Endpoints ---


@require_POST
def api_analyze_view(request: HttpRequest) -> JsonResponse:
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid request payload. Please submit valid JSON."}, status=400)

    message = str(payload.get("message", "")).strip()
    channel = str(payload.get("channel", "auto")).strip().lower()
    if channel not in {"auto", "sms", "email", "call"}:
        channel = "auto"

    if len(message) < 8:
        return JsonResponse(
            {"error": "Please paste at least 8 characters of the message you want to analyze."},
            status=400,
        )
    if len(message) > 8000:
        return JsonResponse(
            {"error": "Message is too long. Please limit input to 8,000 characters."},
            status=400,
        )

    result = analyze_message(message, channel=channel)
    session_key = _ensure_session_key(request)
    preview = " ".join(message.split())[:155]
    if len(" ".join(message.split())) > 155:
        preview += "..."

    log = AnalysisLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        session_key=session_key,
        channel=result["channel"],
        message_text=message,
        message_preview=preview,
        risk_level=result["risk_level"],
        risk_score=result["risk_score"],
        category=result["category"],
        indicators=result["indicators"],
        explanation=result["explanation"],
        recommendations=result["recommendations"],
        urls_found=result["urls_found"],
    )

    result["id"] = log.id
    result["created_at"] = timezone.localtime(log.created_at).strftime("%d %b %Y, %I:%M %p")
    result["message_preview"] = log.message_preview
    result["saved_to_account"] = request.user.is_authenticated
    return JsonResponse(result)


@login_required
@require_http_methods(["DELETE"])
def api_delete_analysis_view(request: HttpRequest, pk: int) -> JsonResponse:
    log = get_object_or_404(AnalysisLog, pk=pk, user=request.user)
    log.delete()
    return JsonResponse({"ok": True, "id": pk})


@require_GET
def api_health_view(request: HttpRequest) -> JsonResponse:
    vendor = connection.vendor
    return JsonResponse({"status": "ok", "database": vendor})


# --- Authentication & Dashboard ---


@require_http_methods(["GET", "POST"])
def register_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = StyledRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        _sync_guest_progress_to_user(request, user)
        login(request, user)
        messages.success(request, f"Welcome to CyberSafe, {_display_name_for_user(user)}.")
        next_url = request.GET.get("next")
        if next_url and next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect("dashboard")
    return render(request, "auth/register.html", {"form": form, "active_nav": "auth"})


@require_http_methods(["GET", "POST"])
def login_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = StyledLoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        _sync_guest_progress_to_user(request, user)
        login(request, user)
        messages.success(request, f"Welcome back, {_display_name_for_user(user)}.")
        next_url = request.POST.get("next") or request.GET.get("next")
        if next_url and next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect("dashboard")
    return render(request, "auth/login.html", {"form": form, "active_nav": "auth"})


@require_POST
def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("home")


@login_required
@require_GET
def dashboard_view(request: HttpRequest) -> HttpResponse:
    module_items, completed_count, total_modules = _get_modules_with_status(request)
    attempts = list(QuizAttempt.objects.filter(user=request.user)[:8])
    certificates = list(Certificate.objects.filter(user=request.user)[:8])
    analyses = list(AnalysisLog.objects.filter(user=request.user)[:8])
    progress_percent = round((completed_count / total_modules) * 100) if total_modules else 0

    return render(
        request,
        "dashboard.html",
        {
            "active_nav": "dashboard",
            "module_items": module_items,
            "completed_count": completed_count,
            "total_modules": total_modules,
            "progress_percent": progress_percent,
            "attempts": attempts,
            "certificates": certificates,
            "analyses": analyses,
            "display_name": _display_name_for_user(request.user),
        },
    )


# --- Informational Pages ---


@require_GET
def about_view(request: HttpRequest) -> HttpResponse:
    return render(request, "about.html", {"active_nav": "about"})


@require_http_methods(["GET", "POST"])
def contact_view(request: HttpRequest) -> HttpResponse:
    initial = {}
    if request.user.is_authenticated:
        initial = {
            "name": _display_name_for_user(request.user),
            "email": request.user.email,
        }
    form = ContactForm(request.POST or None, initial=initial)
    submitted = False
    if request.method == "POST" and form.is_valid():
        form.save()
        submitted = True
        form = ContactForm()
        messages.success(request, "Thank you — your message has been received.")
    return render(
        request,
        "contact.html",
        {"active_nav": "about", "form": form, "submitted": submitted},
    )


@require_GET
def privacy_view(request: HttpRequest) -> HttpResponse:
    return render(request, "privacy.html", {"active_nav": "about"})
