from django.utils import timezone


def site_context(request) -> dict:
    return {
        "site_name": "CyberSafe",
        "site_tagline": "Cyber Security Awareness Platform for Phishing, Digital Arrest Scams, and Malicious Applications.",
        "current_year": timezone.now().year,
    }
