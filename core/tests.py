import json

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from core.analyzer_engine import analyze_message
from core.models import (
    AnalysisLog,
    Certificate,
    ContactMessage,
    LearningModule,
    LessonProgress,
    QuizAttempt,
    QuizQuestion,
)


class AnalyzerEngineTests(TestCase):
    def test_detects_phishing_high_risk(self) -> None:
        result = analyze_message(
            "URGENT: Your SBI KYC has expired today! Account blocked in 2 hours. "
            "Share your OTP at http://sbi-kyc-verify.xyz/login immediately.",
            channel="auto",
        )
        self.assertEqual(result["risk_level"], "high")
        self.assertGreaterEqual(result["risk_score"], 55)
        self.assertEqual(result["category_key"], "phishing")
        self.assertTrue(result["urls_found"])
        self.assertTrue(result["indicators"])
        self.assertTrue(result["recommendations"])

    def test_detects_digital_arrest_high_risk(self) -> None:
        result = analyze_message(
            "This is Inspector Verma from Mumbai Cyber Crime Cell and CBI. An illegal parcel "
            "linked to your Aadhaar was seized by customs. A non-bailable arrest warrant is active. "
            "You are under digital arrest. Stay on WhatsApp video call, do not inform family, and "
            "transfer Rs. 2,50,000 to the RBI safe verification account.",
            channel="call",
        )
        self.assertEqual(result["risk_level"], "high")
        self.assertEqual(result["category_key"], "digital_arrest")
        self.assertTrue(any("1930" in rec for rec in result["recommendations"]))

    def test_detects_malicious_apk_high_risk(self) -> None:
        result = analyze_message(
            "Install RTO_Challan_2026.apk to view your fine. Enable unknown sources, "
            "bypass Play Protect, and grant Accessibility and read SMS permissions.",
            channel="sms",
        )
        self.assertEqual(result["risk_level"], "high")
        self.assertEqual(result["category_key"], "malicious_app")

    def test_detects_medium_risk_suspicious_link(self) -> None:
        result = analyze_message(
            "Your delivery update is pending. Click here to review: https://bit.ly/3xYzAbC",
            channel="sms",
        )
        self.assertEqual(result["risk_level"], "medium")
        self.assertGreaterEqual(result["risk_score"], 25)
        self.assertLess(result["risk_score"], 55)

    def test_benign_otp_notice_stays_low_risk(self) -> None:
        result = analyze_message(
            "Your OTP for login is 482910. It is valid for 5 minutes. Do not share this OTP with anyone.",
            channel="sms",
        )
        self.assertEqual(result["risk_level"], "low")
        self.assertLess(result["risk_score"], 25)

    def test_normal_conversation_low_risk(self) -> None:
        result = analyze_message(
            "Hey, are we still meeting at the library around 4 PM to review the project slides?",
            channel="sms",
        )
        self.assertEqual(result["risk_level"], "low")
        self.assertEqual(result["risk_score"], 0)


class CyberSafeIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        call_command("seed_cybersafe")

    def test_seed_is_idempotent(self) -> None:
        call_command("seed_cybersafe")
        self.assertEqual(LearningModule.objects.count(), 3)
        self.assertEqual(QuizQuestion.objects.count(), 12)

    def test_all_public_pages_render(self) -> None:
        routes = [
            reverse("home"),
            reverse("awareness"),
            reverse("analyzer"),
            reverse("learning_list"),
            reverse("quiz"),
            reverse("about"),
            reverse("contact"),
            reverse("privacy"),
            reverse("login"),
            reverse("register"),
            reverse("api_health"),
        ]
        for mod in LearningModule.objects.all():
            routes.append(reverse("learning_detail", args=[mod.slug]))

        for url in routes:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"Failed GET {url}")

    def test_api_analyze_validation_and_persistence(self) -> None:
        bad = self.client.post(
            reverse("api_analyze"),
            data=json.dumps({"message": "hi"}),
            content_type="application/json",
        )
        self.assertEqual(bad.status_code, 400)

        good = self.client.post(
            reverse("api_analyze"),
            data=json.dumps(
                {
                    "message": "Urgent! Install Wedding_Invite.apk and disable Play Protect immediately.",
                    "channel": "sms",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(good.status_code, 200)
        payload = good.json()
        self.assertEqual(payload["risk_level"], "high")
        self.assertTrue(AnalysisLog.objects.filter(id=payload["id"]).exists())

    def test_analysis_delete_enforces_ownership(self) -> None:
        user_a = User.objects.create_user(username="alice", email="alice@example.com", password="StrongPassword123!")
        user_b = User.objects.create_user(username="bob", email="bob@example.com", password="StrongPassword123!")
        log = AnalysisLog.objects.create(
            user=user_a,
            channel="sms",
            message_text="Test phishing message content",
            message_preview="Test phishing message content",
            risk_level="medium",
            risk_score=30,
            category="Phishing",
            explanation="Test",
        )
        self.client.force_login(user_b)
        resp = self.client.delete(reverse("api_delete_analysis", args=[log.id]))
        self.assertEqual(resp.status_code, 404)
        self.assertTrue(AnalysisLog.objects.filter(id=log.id).exists())

        self.client.force_login(user_a)
        resp_ok = self.client.delete(reverse("api_delete_analysis", args=[log.id]))
        self.assertEqual(resp_ok.status_code, 200)
        self.assertFalse(AnalysisLog.objects.filter(id=log.id).exists())

    def test_guest_progress_syncs_on_register(self) -> None:
        self.client.post(reverse("learning_complete", args=["phishing-awareness"]))
        resp = self.client.post(
            reverse("register"),
            data={
                "full_name": "Karthik DC",
                "username": "karthikdc",
                "email": "karthik@example.com",
                "password1": "SafePass!2026",
                "password2": "SafePass!2026",
            },
        )
        self.assertRedirects(resp, reverse("dashboard"))
        user = User.objects.get(username="karthikdc")
        self.assertTrue(LessonProgress.objects.filter(user=user, module__slug="phishing-awareness", completed=True).exists())

    def test_quiz_pass_issues_pdf_certificate_and_verifies(self) -> None:
        user = User.objects.create_user(
            username="learner1",
            email="learner1@example.com",
            password="SafePassword123!",
            first_name="Asha",
            last_name="Rao",
        )
        self.client.force_login(user)

        answers = {f"question_{q.id}": str(q.correct_index) for q in QuizQuestion.objects.all()}
        submit_resp = self.client.post(reverse("quiz_submit"), data=answers)
        self.assertEqual(submit_resp.status_code, 302)

        attempt = QuizAttempt.objects.get(user=user)
        self.assertTrue(attempt.passed)
        self.assertEqual(attempt.percentage, 100)

        cert = Certificate.objects.get(attempt=attempt)
        self.assertEqual(cert.recipient_name, "Asha Rao")

        result_resp = self.client.get(reverse("quiz_result", args=[attempt.id]))
        self.assertEqual(result_resp.status_code, 200)
        self.assertContains(result_resp, cert.certificate_code)

        pdf_resp = self.client.get(reverse("certificate_download", args=[cert.id]))
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertEqual(pdf_resp["Content-Type"], "application/pdf")
        pdf_bytes = b"".join(pdf_resp.streaming_content)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertGreater(len(pdf_bytes), 1000)

        verify_resp = self.client.get(reverse("certificate_verify", args=[cert.certificate_code]))
        self.assertEqual(verify_resp.status_code, 200)
        self.assertContains(verify_resp, "Asha Rao")

    def test_guest_quiz_pass_can_issue_named_certificate(self) -> None:
        answers = {f"question_{q.id}": str(q.correct_index) for q in QuizQuestion.objects.all()}
        self.client.post(reverse("quiz_submit"), data=answers)
        attempt = QuizAttempt.objects.first()
        self.assertIsNotNone(attempt)
        self.assertTrue(attempt.passed)

        issue_resp = self.client.post(
            reverse("certificate_issue", args=[attempt.id]),
            data={"recipient_name": "Meera Nair"},
        )
        self.assertEqual(issue_resp.status_code, 302)
        cert = Certificate.objects.get(attempt=attempt)
        self.assertEqual(cert.recipient_name, "Meera Nair")

        pdf_resp = self.client.get(reverse("certificate_download", args=[cert.id]))
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertTrue(b"".join(pdf_resp.streaming_content).startswith(b"%PDF-"))

    def test_quiz_fail_blocks_certificate_issuance(self) -> None:
        answers = {
            f"question_{q.id}": str((q.correct_index + 1) % len(q.options))
            for q in QuizQuestion.objects.all()
        }
        self.client.post(reverse("quiz_submit"), data=answers)
        attempt = QuizAttempt.objects.first()
        self.assertFalse(attempt.passed)
        self.client.post(
            reverse("certificate_issue", args=[attempt.id]),
            data={"recipient_name": "Test User"},
        )
        self.assertFalse(Certificate.objects.filter(attempt=attempt).exists())

    def test_contact_form_persists_message(self) -> None:
        resp = self.client.post(
            reverse("contact"),
            data={
                "name": "Rohan",
                "email": "rohan@example.com",
                "subject": "New scam SMS report",
                "message": "I received a fake electricity bill disconnection SMS asking to install an app.",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
