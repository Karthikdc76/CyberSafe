"""Weighted multi-signal scam message analyzer engine for CyberSafe.

Evaluates SMS, WhatsApp messages, emails, and call transcripts across
phishing, digital arrest scams, malicious applications, financial coercion,
URL reputation heuristics, and urgency/social-engineering cues.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import urlparse


@dataclass(frozen=True)
class SignalRule:
    rule_id: str
    category: str
    label: str
    weight: int
    severity: str  # "low" | "medium" | "high"
    pattern: re.Pattern[str]
    detail: str


URL_REGEX = re.compile(
    r"(?:https?://[^\s<>\"')]+|www\.[^\s<>\"')]+|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|in|org|net|co|io|xyz|top|click|zip|tk|ml|ga|cf|gq|info|support|buzz|rest|shop|online|live|icu|site|vip|app|apk)(?:/[^\s<>\"')]*)?)",
    re.IGNORECASE,
)

EMAIL_REGEX = re.compile(r"\b[a-zA-Z0-9._%+-]+@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b")
PHONE_REGEX = re.compile(r"(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}|\b1\d{9,10}\b")
IP_URL_REGEX = re.compile(r"https?://\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?(?:/\S*)?", re.IGNORECASE)

SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "is.gd",
    "rb.gy",
    "cutt.ly",
    "shorturl.at",
    "ow.ly",
    "tiny.cc",
    "surl.li",
    "rebrand.ly",
    "linktr.ee",
    "gg.gg",
    "v.gd",
}

SUSPICIOUS_TLDS = {
    "xyz",
    "top",
    "click",
    "zip",
    "tk",
    "ml",
    "ga",
    "cf",
    "gq",
    "info",
    "support",
    "buzz",
    "rest",
    "shop",
    "online",
    "live",
    "icu",
    "site",
    "vip",
    "club",
}

BRAND_KEYWORDS = (
    "sbi",
    "hdfc",
    "icici",
    "axis",
    "kotak",
    "pnb",
    "paytm",
    "phonepe",
    "gpay",
    "upi",
    "amazon",
    "flipkart",
    "fedex",
    "dhl",
    "bluedart",
    "indiapost",
    "parivahan",
    "echallan",
    "challan",
    "incometax",
    "epfo",
    "uidai",
    "aadhaar",
    "pan",
    "kyc",
    "trai",
    "cbi",
    "rbi",
    "police",
    "customs",
    "netflix",
    "microsoft",
    "google",
    "apple",
    "whatsapp",
    "bescom",
    "tata",
    "jio",
    "airtel",
)

OFFICIAL_LEGIT_DOMAINS = {
    "sbi.co.in",
    "onlinesbi.sbi",
    "hdfcbank.com",
    "icicibank.com",
    "axisbank.com",
    "kotak.com",
    "pnbindia.in",
    "rbi.org.in",
    "incometax.gov.in",
    "uidai.gov.in",
    "parivahan.gov.in",
    "cybercrime.gov.in",
    "epfindia.gov.in",
    "indiapost.gov.in",
    "trai.gov.in",
    "google.com",
    "microsoft.com",
    "apple.com",
    "amazon.in",
    "amazon.com",
    "flipkart.com",
    "fedex.com",
    "dhl.com",
    "paytm.com",
    "phonepe.com",
}

FREE_EMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "yahoo.in",
    "hotmail.com",
    "outlook.com",
    "proton.me",
    "protonmail.com",
    "rediffmail.com",
}

RULES: tuple[SignalRule, ...] = (
    # --- Digital Arrest & Authority Impersonation ---
    SignalRule(
        "da_explicit",
        "digital_arrest",
        "Explicit digital arrest claim",
        42,
        "high",
        re.compile(r"\b(?:digital\s+arrest|virtual\s+arrest|online\s+arrest|cyber\s+arrest|under\s+house\s+arrest)\b", re.I),
        "Law enforcement agencies never place citizens under 'digital arrest' over a phone or video call.",
    ),
    SignalRule(
        "da_agency",
        "digital_arrest",
        "Law enforcement or regulator impersonation",
        22,
        "high",
        re.compile(
            r"\b(?:cbi|central\s+bureau|enforcement\s+directorate|\bed\b\s+(?:office|notice|summon|case)|ncb|narcotics|cyber\s*crime\s*(?:cell|branch|police)|mumbai\s+police|delhi\s+police|crime\s+branch|supreme\s+court|high\s+court|interpol|customs\s+(?:officer|department)|trai|telecom\s+regulatory)\b",
            re.I,
        ),
        "Scammers routinely impersonate police, CBI, ED, TRAI, or customs officials to trigger panic.",
    ),
    SignalRule(
        "da_warrant",
        "digital_arrest",
        "Arrest warrant or criminal accusation",
        26,
        "high",
        re.compile(
            r"\b(?:arrest\s+warrant|non[-\s]?bailable|money\s+laundering|illegal\s+parcel|drugs?\s+found|mdma|passports?\s+seized|fir\s+(?:registered|filed)|case\s+registered|hawala|terror\s+funding|aadhaar\s+(?:misused|linked\s+to\s+crime)|sim\s+(?:will\s+be\s+)?(?:blocked|disconnected|deactivated))\b",
            re.I,
        ),
        "Threats of sudden arrest, illegal parcels, or criminal FIRs are core intimidation tactics in digital arrest scams.",
    ),
    SignalRule(
        "da_isolation",
        "digital_arrest",
        "Coerced video call or secrecy demand",
        30,
        "high",
        re.compile(
            r"\b(?:stay\s+on\s+(?:the\s+)?(?:video\s+)?call|do\s+not\s+disconnect|skype|whatsapp\s+video|zoom\s+call|camera\s+on|do\s+not\s+(?:tell|inform|contact)\s+(?:anyone|family|friends|lawyer)|keep\s+(?:this|it)\s+(?:confidential|secret)|secret\s+investigation|under\s+(?:constant\s+)?surveillance)\b",
            re.I,
        ),
        "Demanding continuous video surveillance or secrecy is designed to cut you off from family and fact-checking.",
    ),
    SignalRule(
        "da_safe_account",
        "digital_arrest",
        "Fake verification or 'safe account' transfer",
        34,
        "high",
        re.compile(
            r"\b(?:safe\s+account|rbi\s+verification\s+account|security\s+deposit|bail\s+(?:amount|deposit)|clearance\s+certificate|transfer\s+(?:all\s+)?(?:your\s+)?(?:funds|balance|money)\s+for\s+verification|verify\s+your\s+funds|refundable\s+deposit)\b",
            re.I,
        ),
        "No court, police department, or RBI official asks you to transfer money to a 'safe' or verification account.",
    ),
    # --- Malicious Applications & Device Compromise ---
    SignalRule(
        "app_apk_file",
        "malicious_app",
        "Suspicious APK or executable reference",
        34,
        "high",
        re.compile(r"\b[\w-]{2,}\.(?:apk|xapk|exe|msi|scr|bat|vbs)\b", re.I),
        "Unsolicited APK or executable files (such as fake challan, bank, or invitation apps) commonly carry spyware or banking trojans.",
    ),
    SignalRule(
        "app_sideload",
        "malicious_app",
        "Sideloading or Play Protect bypass",
        30,
        "high",
        re.compile(
            r"\b(?:install\s+(?:the\s+)?(?:attached\s+)?apk|sideload|unknown\s+sources|bypass\s+play\s*protect|disable\s+play\s*protect|turn\s+off\s+(?:antivirus|security)|mod\s+apk|cracked\s+app|download\s+app\s+(?:from|via)\s+link)\b",
            re.I,
        ),
        "Instructions to install apps outside official stores or disable security protections bypass built-in malware checks.",
    ),
    SignalRule(
        "app_remote_access",
        "malicious_app",
        "Remote access or screen-sharing tool request",
        34,
        "high",
        re.compile(
            r"\b(?:anydesk|teamviewer|quicksupport|rustdesk|ammyy|remote\s+(?:access|support|desktop)\s+app|share\s+(?:your\s+)?screen|give\s+access\s+code|9[-\s]?digit\s+code)\b",
            re.I,
        ),
        "Remote-access apps allow attackers to see OTPs, read banking screens, and control your device directly.",
    ),
    SignalRule(
        "app_dangerous_perms",
        "malicious_app",
        "High-risk permission request",
        24,
        "medium",
        re.compile(
            r"\b(?:accessibility\s+(?:permission|service|access)|read\s+sms|sms\s+permission|call\s+forwarding|overlay\s+permission|allow\s+all\s+permissions|grant\s+contacts\s+and\s+gallery)\b",
            re.I,
        ),
        "Requesting Accessibility, SMS-reading, or overlay permissions enables malware to intercept OTPs and steal credentials.",
    ),
    SignalRule(
        "app_lure_name",
        "malicious_app",
        "Common malicious app lure",
        20,
        "medium",
        re.compile(
            r"\b(?:wedding\s+invitation|e[-\s]?challan|rto\s+challan|pm\s+kisan|instant\s+loan\s+app|fast\s+cash\s+loan|5g\s+update\s+app|bank\s+support\s+app|customer\s+care\s+app|reward\s+app)\b",
            re.I,
        ),
        "Attackers frequently disguise malicious APK installers as wedding invites, traffic challans, welfare schemes, or loan apps.",
    ),
    # --- Phishing & Credential Harvesting ---
    SignalRule(
        "phish_urgency",
        "phishing",
        "High-pressure urgency or deadline",
        16,
        "medium",
        re.compile(
            r"\b(?:urgent(?:ly)?|immediately|within\s+(?:1|2|6|12|24)\s+hours?|expires?\s+today|last\s+(?:chance|warning)|final\s+(?:notice|warning|reminder)|act\s+now|right\s+away|account\s+will\s+be\s+(?:closed|blocked|suspended|frozen)|power\s+(?:will\s+be\s+)?(?:cut|disconnected)|electricity\s+(?:will\s+be\s+)?disconnected)\b",
            re.I,
        ),
        "Urgent deadlines pressure recipients into clicking or replying before verifying the sender.",
    ),
    SignalRule(
        "phish_kyc",
        "phishing",
        "Account verification or KYC lure",
        18,
        "medium",
        re.compile(
            r"\b(?:update\s+(?:your\s+)?(?:kyc|pan|aadhaar|bank|details)|kyc\s+(?:pending|expired|suspended|blocked|verification)|re[-\s]?verify\s+(?:your\s+)?account|confirm\s+(?:your\s+)?identity|reactivate\s+(?:your\s+)?account|account\s+(?:has\s+been\s+)?(?:suspended|locked|compromised|flagged)|unusual\s+(?:login|activity))\b",
            re.I,
        ),
        "Fake KYC expiry and account-suspension alerts are among the most common phishing pretexts.",
    ),
    SignalRule(
        "phish_credentials",
        "phishing",
        "Request for OTP, PIN, or login secrets",
        28,
        "high",
        re.compile(
            r"\b(?:share\s+(?:your\s+)?(?:otp|pin|cvv|password|mpin|code)|send\s+(?:me\s+)?(?:the\s+)?otp|enter\s+(?:your\s+)?(?:otp|pin|cvv|password|card\s+number|netbanking)|provide\s+(?:your\s+)?(?:cvv|password|upi\s+pin|login\s+credentials)|verify\s+(?:with|using)\s+(?:your\s+)?(?:otp|pin|password))\b",
            re.I,
        ),
        "Legitimate banks and support teams never ask you to share or enter OTPs, PINs, CVVs, or passwords over messages or calls.",
    ),
    SignalRule(
        "phish_click_link",
        "phishing",
        "Prompt to click an external link",
        12,
        "low",
        re.compile(
            r"\b(?:click\s+(?:here|the\s+link|below)|tap\s+(?:here|the\s+link|below)|open\s+the\s+link|visit\s+(?:this|the)\s+link|follow\s+the\s+link|claim\s+(?:now|here|your\s+(?:prize|refund|reward)))\b",
            re.I,
        ),
        "Phrases urging you to click an embedded link should be treated carefully; navigate directly via the official app or website instead.",
    ),
    SignalRule(
        "phish_prize_job",
        "phishing",
        "Too-good-to-be-true reward or job offer",
        20,
        "medium",
        re.compile(
            r"\b(?:congratulations!?\s+you\s+(?:have\s+)?won|lottery|jackpot|cashback\s+pending|unclaimed\s+refund|tax\s+refund\s+approved|earn\s+(?:rs\.?|₹|\$)?\s?\d[\d,]*\s*(?:per\s+day|daily)|part[-\s]?time\s+(?:job|work)\s+from\s+home|prepaid\s+task|like\s+and\s+subscribe\s+task|double\s+your\s+money|guaranteed\s+returns?)\b",
            re.I,
        ),
        "Unexpected prizes, refunds, and high-pay daily task offers frequently lead to phishing forms or advance-fee scams.",
    ),
    # --- Financial Coercion ---
    SignalRule(
        "fin_payment",
        "financial_scam",
        "Irreversible payment or fee request",
        22,
        "medium",
        re.compile(
            r"\b(?:scan\s+(?:the\s+)?qr(?:\s+code)?\s+to\s+(?:receive|get|claim)|upi\s+collect|approve\s+(?:the\s+)?request|gift\s+cards?|crypto(?:currency)?|usdt|bitcoin|wire\s+transfer|processing\s+fee|registration\s+fee|clearance\s+fee|customs?\s+fee|pay\s+(?:now|immediately)\s+(?:rs\.?|₹|\$|inr))\b",
            re.I,
        ),
        "You never need to scan a QR code or pay a fee to receive a refund, prize, or legitimate payment.",
    ),
    SignalRule(
        "fin_money_threat",
        "financial_scam",
        "Transfer amount demand",
        18,
        "medium",
        re.compile(
            r"\b(?:transfer|send|deposit|remit)\s+(?:an?\s+amount\s+of\s+)?(?:rs\.?|₹|\$|inr)\s?\d[\d,]*(?:\.\d+)?|\b(?:rs\.?|₹|\$|inr)\s?\d{2,}(?:,\d{2,})*\b.{0,28}\b(?:transfer|fine|penalty|fee|deposit|refund|pay)\b",
            re.I,
        ),
        "Specific monetary amounts paired with urgent transfer or penalty requests indicate financial coercion.",
    ),
)

BENIGN_REMINDER_PATTERNS = (
    re.compile(r"\b(?:do\s+not|don't|never)\s+share\s+(?:this\s+|your\s+)?(?:otp|pin|cvv|password|code)\b", re.I),
    re.compile(r"\b(?:if\s+not\s+you|not\s+requested\s+by\s+you|did\s+not\s+initiate)\b", re.I),
    re.compile(r"\b(?:valid\s+for\s+\d+\s+min(?:ute)?s?)\b", re.I),
    re.compile(r"\b(?:debited\s+by|credited\s+by|avl\s+bal|available\s+balance)\b", re.I),
)

CATEGORY_LABELS = {
    "digital_arrest": "Digital Arrest & Impersonation Scam",
    "malicious_app": "Malicious Application / Spyware Risk",
    "phishing": "Phishing & Credential Harvesting",
    "financial_scam": "Financial / Payment Coercion Scam",
    "benign": "No Strong Threat Pattern Detected",
}


def _extract_snippet(text: str, start: int, end: int, radius: int = 34) -> str:
    left = max(0, start - radius)
    right = min(len(text), end + radius)
    snippet = " ".join(text[left:right].split())
    if left > 0:
        snippet = "..." + snippet
    if right < len(text):
        snippet = snippet + "..."
    return snippet


def _normalize_url(raw: str) -> str:
    cleaned = raw.rstrip(".,;:!?)\"'")
    if cleaned.lower().startswith(("http://", "https://")):
        return cleaned
    return "http://" + cleaned


def _extract_domain(url_str: str) -> str:
    try:
        parsed = urlparse(_normalize_url(url_str))
        return (parsed.hostname or "").lower().lstrip("www.")
    except ValueError:
        return ""


def _inspect_urls(text: str) -> tuple[list[dict], list[str], int, dict[str, int]]:
    indicators: list[dict] = []
    urls_found: list[str] = []
    bonus = 0
    category_points: dict[str, int] = {}
    seen_urls: set[str] = set()

    for match in URL_REGEX.finditer(text):
        raw_url = match.group(0).rstrip(".,;:!?)\"'")
        low = raw_url.lower()
        if low in seen_urls or low.endswith((".png", ".jpg", ".jpeg", ".gif")):
            continue
        # Skip email domains accidentally matched as bare domains
        if match.start() > 0 and text[match.start() - 1] == "@":
            continue
        # Skip pure file names like "wedding.apk" from double-counting as domains only if no slash/scheme
        seen_urls.add(low)
        urls_found.append(raw_url)
        domain = _extract_domain(raw_url)
        is_official = any(domain == d or domain.endswith("." + d) for d in OFFICIAL_LEGIT_DOMAINS)

        if IP_URL_REGEX.match(raw_url):
            bonus += 28
            category_points["phishing"] = category_points.get("phishing", 0) + 28
            indicators.append(
                {
                    "label": "Raw IP address link",
                    "severity": "high",
                    "category": "phishing",
                    "evidence": raw_url,
                    "detail": "Links pointing directly to a numeric IP address bypass domain trust and are strongly associated with phishing or malware hosting.",
                }
            )
            continue

        if domain in SHORTENER_DOMAINS:
            bonus += 18
            category_points["phishing"] = category_points.get("phishing", 0) + 18
            indicators.append(
                {
                    "label": "Shortened URL hiding destination",
                    "severity": "medium",
                    "category": "phishing",
                    "evidence": raw_url,
                    "detail": "URL shorteners mask the real destination site and are widely used in SMS and email phishing.",
                }
            )

        if "xn--" in domain:
            bonus += 26
            category_points["phishing"] = category_points.get("phishing", 0) + 26
            indicators.append(
                {
                    "label": "Punycode lookalike domain",
                    "severity": "high",
                    "category": "phishing",
                    "evidence": raw_url,
                    "detail": "Internationalized punycode domains can visually imitate trusted brands using lookalike characters.",
                }
            )

        if "@" in raw_url and "://" in raw_url:
            bonus += 24
            category_points["phishing"] = category_points.get("phishing", 0) + 24
            indicators.append(
                {
                    "label": "Embedded '@' credential/redirect trick",
                    "severity": "high",
                    "category": "phishing",
                    "evidence": raw_url,
                    "detail": "Browsers ignore text before '@' in a URL, hiding the true server being visited.",
                }
            )

        tld = domain.rsplit(".", 1)[-1] if "." in domain else ""
        if tld in SUSPICIOUS_TLDS and not is_official:
            bonus += 16
            category_points["phishing"] = category_points.get("phishing", 0) + 16
            indicators.append(
                {
                    "label": f"High-risk top-level domain (.{tld})",
                    "severity": "medium",
                    "category": "phishing",
                    "evidence": raw_url,
                    "detail": f"Domains ending in .{tld} are disproportionately used for disposable phishing and scam campaigns.",
                }
            )

        if domain and not is_official:
            matched_brands = [b for b in BRAND_KEYWORDS if b in domain]
            if matched_brands and ("-" in domain or domain.count(".") >= 2 or tld in SUSPICIOUS_TLDS or "verify" in low or "kyc" in low or "update" in low or "secure" in low or "login" in low):
                bonus += 24
                category_points["phishing"] = category_points.get("phishing", 0) + 24
                indicators.append(
                    {
                        "label": "Possible brand or agency lookalike domain",
                        "severity": "high",
                        "category": "phishing",
                        "evidence": raw_url,
                        "detail": f"The domain references '{matched_brands[0].upper()}' on an unofficial web address rather than the verified organization domain.",
                    }
                )

        if re.search(r"\.(?:apk|xapk|exe|msi|scr)(?:\?|$)", low):
            bonus += 32
            category_points["malicious_app"] = category_points.get("malicious_app", 0) + 32
            indicators.append(
                {
                    "label": "Direct executable or APK download link",
                    "severity": "high",
                    "category": "malicious_app",
                    "evidence": raw_url,
                    "detail": "Direct links to APK or installer files bypass app-store screening and carry high malware risk.",
                }
            )

        if raw_url.lower().startswith("http://") and not is_official:
            bonus += 8
            category_points["phishing"] = category_points.get("phishing", 0) + 8
            indicators.append(
                {
                    "label": "Unencrypted HTTP link",
                    "severity": "low",
                    "category": "phishing",
                    "evidence": raw_url,
                    "detail": "Unencrypted HTTP links lack TLS protection and should never be used for logins, KYC, or payments.",
                }
            )

    return indicators, urls_found[:10], bonus, category_points


def _build_recommendations(risk_level: str, primary_category: str, has_urls: bool) -> list[str]:
    if risk_level == "low":
        tips = [
            "Stay cautious with unsolicited requests even when a message looks routine.",
            "Always verify unexpected account or payment notices directly through the official app or website.",
        ]
        if has_urls:
            tips.append("Check the exact domain spelling before signing in through any embedded link.")
        tips.append("Never share OTPs, UPI PINs, CVVs, or passwords with anyone.")
        return tips

    recs: list[str] = []
    if primary_category == "digital_arrest":
        recs.extend(
            [
                "Disconnect immediately — real police, CBI, ED, TRAI, or customs officials never conduct 'digital arrests' over video calls.",
                "Do not transfer any money to a 'safe' or 'verification' account and do not stay isolated on the call.",
                "Verify independently by speaking with a trusted family member and visiting your local police station if needed.",
                "Report the caller number and transaction details to the National Cyber Crime Helpline (1930) or cybercrime.gov.in.",
            ]
        )
    elif primary_category == "malicious_app":
        recs.extend(
            [
                "Do not download, open, or install any APK or executable sent via SMS, WhatsApp, or email.",
                "Do not install remote-access tools (such as AnyDesk or TeamViewer) on the instruction of an unknown caller.",
                "If an unknown app was already installed, turn off mobile data/Wi-Fi, uninstall it, and revoke suspicious Accessibility or SMS permissions.",
                "Change banking passwords from a separate clean device and scan your phone with Google Play Protect.",
            ]
        )
    elif primary_category == "financial_scam":
        recs.extend(
            [
                "Do not scan QR codes, approve UPI collect requests, or pay 'clearance' or 'processing' fees to receive money.",
                "Independently verify any claimed refund, fine, or reward using the official provider app or customer helpline.",
                "If money has already been debited, notify your bank immediately and report to cybercrime.gov.in or call 1930.",
            ]
        )
    else:
        recs.extend(
            [
                "Do not click links, download attachments, or reply with OTPs, PINs, or login credentials.",
                "Open the official website or mobile app manually (do not use the link inside the message) to verify account status.",
                "Block and report the sender as spam or phishing inside your messaging or email client.",
                "If you already entered credentials, change your password immediately and enable two-factor authentication (2FA).",
            ]
        )
    return recs


def _build_explanation(
    risk_level: str,
    primary_category: str,
    score: int,
    indicators: list[dict],
    channel_label: str,
    benign_note: bool,
) -> str:
    if risk_level == "low":
        if benign_note:
            return (
                f"This {channel_label.lower()} closely resembles a routine security notice or normal message "
                "(for example, it explicitly warns against sharing an OTP and lacks malicious links or coercion cues). "
                "Continue verifying independently if you did not request it."
            )
        if not indicators:
            return (
                f"Our analysis of this {channel_label.lower()} did not find strong phishing, digital arrest, "
                "or malicious application patterns. Treat unexpected requests cautiously and verify senders independently."
            )
        return (
            f"Only minor cautionary cues were detected (risk score {score}/100). "
            "There is not enough evidence to classify this message as a confirmed scam, though you should double-check any unfamiliar sender or link."
        )

    top_labels = [item["label"].lower() for item in indicators[:3]]
    joined = ", ".join(top_labels[:-1]) + f" and {top_labels[-1]}" if len(top_labels) > 1 else top_labels[0]
    category_title = CATEGORY_LABELS.get(primary_category, "suspicious activity")

    if risk_level == "high":
        return (
            f"This {channel_label.lower()} scored {score}/100 and strongly aligns with a {category_title}. "
            f"Key warning signs include {joined}. High-risk combinations like urgency, impersonation, "
            "coercion, or unsafe links/apps warrant stopping all interaction immediately."
        )

    return (
        f"This {channel_label.lower()} scored {score}/100 and shows moderate warning signs associated with "
        f"{category_title.lower()}, including {joined}. Do not act on the instructions until you independently verify the sender through an official channel."
    )


def _detect_channel(message: str, selected_channel: str) -> str:
    if selected_channel in {"sms", "email", "call"}:
        return selected_channel
    lower = message.lower()
    if any(cue in lower for cue in ("subject:", "dear customer", "regards,", "sincerely,", "from:")):
        return "email"
    if any(cue in lower for cue in ("video call", "stay on the call", "speaking from", "caller", "recorded line", "don't disconnect")):
        return "call"
    return "sms"


def _dedupe_indicators(items: Iterable[dict]) -> list[dict]:
    seen: set[tuple[str, str]] = set()
    result: list[dict] = []
    severity_rank = {"high": 0, "medium": 1, "low": 2}
    for item in items:
        key = (item["label"], item["evidence"][:40].lower())
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    result.sort(key=lambda x: severity_rank.get(x["severity"], 3))
    return result


def analyze_message(message: str, channel: str = "auto") -> dict:
    """Analyze a suspicious message and return a structured risk assessment."""
    cleaned = message.strip()
    effective_channel = _detect_channel(cleaned, channel)
    channel_names = {
        "sms": "SMS / WhatsApp message",
        "email": "email",
        "call": "call transcript",
    }

    indicators: list[dict] = []
    category_points: dict[str, int] = {}
    raw_score = 0
    matched_rule_ids: set[str] = set()

    for rule in RULES:
        match = rule.pattern.search(cleaned)
        if not match:
            continue
        matched_rule_ids.add(rule.rule_id)
        raw_score += rule.weight
        category_points[rule.category] = category_points.get(rule.category, 0) + rule.weight
        indicators.append(
            {
                "label": rule.label,
                "severity": rule.severity,
                "category": rule.category,
                "evidence": _extract_snippet(cleaned, match.start(), match.end()),
                "detail": rule.detail,
            }
        )

    url_indicators, urls_found, url_score, url_cats = _inspect_urls(cleaned)
    indicators.extend(url_indicators)
    raw_score += url_score
    for cat, pts in url_cats.items():
        category_points[cat] = category_points.get(cat, 0) + pts

    # Check free email provider impersonating an agency/bank
    email_matches = EMAIL_REGEX.findall(cleaned)
    has_official_claim = any(
        rid in matched_rule_ids for rid in ("da_agency", "phish_kyc", "da_warrant")
    )
    if has_official_claim and any(d.lower() in FREE_EMAIL_DOMAINS for d in email_matches):
        free_addr = next(m.group(0) for m in EMAIL_REGEX.finditer(cleaned) if m.group(1).lower() in FREE_EMAIL_DOMAINS)
        raw_score += 20
        category_points["phishing"] = category_points.get("phishing", 0) + 20
        indicators.append(
            {
                "label": "Personal email domain used for official claim",
                "severity": "high",
                "category": "phishing",
                "evidence": free_addr,
                "detail": "Banks and government agencies do not communicate official notices from free Gmail, Yahoo, or Outlook addresses.",
            }
        )

    # Check unsolicited phone callback paired with urgency/threat
    phone_matches = PHONE_REGEX.findall(cleaned)
    if phone_matches and ("phish_urgency" in matched_rule_ids or "phish_kyc" in matched_rule_ids or "da_agency" in matched_rule_ids):
        raw_score += 10
        indicators.append(
            {
                "label": "Direct mobile callback under urgency",
                "severity": "low",
                "category": "phishing",
                "evidence": phone_matches[0],
                "detail": "Scam notices often direct recipients to call or message a private mobile number instead of an official helpline.",
            }
        )

    # Stylistic pressure check: excessive exclamation marks or shouting uppercase ratio
    alpha_chars = [c for c in cleaned if c.isalpha()]
    if len(alpha_chars) >= 24:
        upper_ratio = sum(1 for c in alpha_chars if c.isupper()) / len(alpha_chars)
        if upper_ratio >= 0.45:
            raw_score += 8
            indicators.append(
                {
                    "label": "Excessive uppercase formatting",
                    "severity": "low",
                    "category": "phishing",
                    "evidence": cleaned[:64] + ("..." if len(cleaned) > 64 else ""),
                    "detail": "Heavy use of ALL-CAPS formatting is frequently used to create anxiety and override careful reading.",
                }
            )
    if cleaned.count("!") >= 3:
        raw_score += 6

    # Combination synergy bonuses for realistic threat patterns
    if "da_agency" in matched_rule_ids and (
        "da_warrant" in matched_rule_ids or "da_isolation" in matched_rule_ids or "da_safe_account" in matched_rule_ids
    ):
        raw_score += 18
        category_points["digital_arrest"] = category_points.get("digital_arrest", 0) + 18

    if ("app_apk_file" in matched_rule_ids or "app_sideload" in matched_rule_ids) and (
        "app_lure_name" in matched_rule_ids or "phish_urgency" in matched_rule_ids or urls_found
    ):
        raw_score += 12
        category_points["malicious_app"] = category_points.get("malicious_app", 0) + 12

    if ("phish_urgency" in matched_rule_ids or "phish_kyc" in matched_rule_ids) and urls_found and "phish_credentials" not in matched_rule_ids:
        raw_score += 10
        category_points["phishing"] = category_points.get("phishing", 0) + 10

    # Benign safety notice dampening (prevents false positives on legitimate OTP SMS alerts)
    benign_matches = sum(1 for pattern in BENIGN_REMINDER_PATTERNS if pattern.search(cleaned))
    has_hard_threat = bool(
        urls_found
        or url_score > 0
        or (
            matched_rule_ids
            & {
                "da_explicit",
                "da_warrant",
                "da_isolation",
                "da_safe_account",
                "app_apk_file",
                "app_sideload",
                "app_remote_access",
                "phish_credentials",
                "fin_payment",
            }
        )
    )
    benign_note = False
    if benign_matches >= 1 and not has_hard_threat:
        raw_score = max(0, raw_score - 22 * benign_matches)
        benign_note = True

    score = max(0, min(100, raw_score))

    if score >= 55:
        risk_level = "high"
    elif score >= 25:
        risk_level = "medium"
    else:
        risk_level = "low"

    if category_points and risk_level != "low":
        primary_category = max(category_points.items(), key=lambda pair: pair[1])[0]
    else:
        primary_category = "benign"

    unique_indicators = _dedupe_indicators(indicators)
    explanation = _build_explanation(
        risk_level=risk_level,
        primary_category=primary_category,
        score=score,
        indicators=unique_indicators,
        channel_label=channel_names[effective_channel],
        benign_note=benign_note,
    )
    recommendations = _build_recommendations(risk_level, primary_category, bool(urls_found))

    return {
        "channel": effective_channel,
        "channel_label": channel_names[effective_channel],
        "risk_level": risk_level,
        "risk_label": f"{risk_level.capitalize()} Risk",
        "risk_score": score,
        "category_key": primary_category,
        "category": CATEGORY_LABELS.get(primary_category, "General Assessment"),
        "indicators": unique_indicators[:10],
        "indicator_count": len(unique_indicators),
        "urls_found": urls_found,
        "explanation": explanation,
        "recommendations": recommendations,
    }
