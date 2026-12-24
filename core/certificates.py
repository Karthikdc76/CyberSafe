"""Editorial PDF certificate generator for CyberSafe using ReportLab."""

from __future__ import annotations

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas


def _draw_shield(c: canvas.Canvas, cx: float, cy: float, size: float, fill_hex: str, check_hex: str) -> None:
    """Draw a clean minimal geometric shield emblem with checkmark."""
    s = size
    path = c.beginPath()
    path.moveTo(cx, cy + s * 0.56)
    path.lineTo(cx + s * 0.44, cy + s * 0.36)
    path.lineTo(cx + s * 0.40, cy - s * 0.05)
    path.curveTo(cx + s * 0.36, cy - s * 0.34, cx + s * 0.14, cy - s * 0.50, cx, cy - s * 0.58)
    path.curveTo(cx - s * 0.14, cy - s * 0.50, cx - s * 0.36, cy - s * 0.34, cx - s * 0.40, cy - s * 0.05)
    path.lineTo(cx - s * 0.44, cy + s * 0.36)
    path.close()

    c.setFillColor(colors.HexColor(fill_hex))
    c.setStrokeColor(colors.HexColor(fill_hex))
    c.setLineWidth(1.2)
    c.drawPath(path, stroke=1, fill=1)

    c.setStrokeColor(colors.HexColor(check_hex))
    c.setLineWidth(2.4)
    c.setLineCap(1)
    c.setLineJoin(1)
    c.line(cx - s * 0.16, cy - s * 0.02, cx - s * 0.03, cy - s * 0.15)
    c.line(cx - s * 0.03, cy - s * 0.15, cx + s * 0.20, cy + s * 0.12)


def generate_certificate_pdf(
    *,
    recipient_name: str,
    course_title: str,
    score_percentage: int,
    certificate_code: str,
    issued_date_str: str,
    verification_url: str = "",
) -> BytesIO:
    """Render a refined landscape PDF certificate matching CyberSafe's palette."""
    buffer = BytesIO()
    width, height = landscape(A4)  # 841.89 x 595.27 pt
    c = canvas.Canvas(buffer, pagesize=(width, height))

    c.setTitle(f"CyberSafe Certificate - {recipient_name}")
    c.setAuthor("CyberSafe Awareness Platform")
    c.setSubject(course_title)

    # Color system
    warm_bg = colors.HexColor("#F5F4F0")
    white = colors.HexColor("#FFFFFF")
    ink = colors.HexColor("#222222")
    muted = colors.HexColor("#777777")
    accent = colors.HexColor("#52745E")
    accent_soft = colors.HexColor("#EBF0EC")
    border = colors.HexColor("#EAE9E5")

    # Outer warm canvas
    c.setFillColor(warm_bg)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # Inner rounded pure white certificate sheet
    margin = 34
    sheet_w = width - margin * 2
    sheet_h = height - margin * 2
    c.setFillColor(white)
    c.setStrokeColor(border)
    c.setLineWidth(1.2)
    c.roundRect(margin, margin, sheet_w, sheet_h, radius=24, fill=1, stroke=1)

    # Delicate inner accent frame
    inner_margin = 52
    c.setStrokeColor(colors.HexColor("#DFDDD7"))
    c.setLineWidth(0.75)
    c.roundRect(
        inner_margin,
        inner_margin,
        width - inner_margin * 2,
        height - inner_margin * 2,
        radius=16,
        fill=0,
        stroke=1,
    )

    center_x = width / 2

    # Soft emblem circle & shield mark
    emblem_y = height - 118
    c.setFillColor(accent_soft)
    c.circle(center_x, emblem_y, 26, fill=1, stroke=0)
    _draw_shield(c, center_x, emblem_y, 26, "#52745E", "#FFFFFF")

    # Wordmark
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(center_x, emblem_y - 44, "CYBERSAFE")

    # Small eyebrow label
    c.setFillColor(accent)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(center_x, height - 196, "CERTIFICATE OF AWARENESS & COMPLETION")

    # Main title
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(center_x, height - 236, "Digital Safety Achievement")

    # Presented to
    c.setFillColor(muted)
    c.setFont("Helvetica", 12)
    c.drawCentredString(center_x, height - 274, "This certificate is proudly presented to")

    # Recipient Name (auto-scaled cleanly for long names)
    display_name = " ".join(recipient_name.strip().split())[:64] or "Learner"
    name_font_size = 34 if len(display_name) <= 24 else 28 if len(display_name) <= 36 else 22
    c.setFillColor(ink)
    c.setFont("Times-Bold", name_font_size)
    c.drawCentredString(center_x, height - 320, display_name)

    # Subtle accent underline beneath recipient name
    line_half = min(210, max(120, len(display_name) * 6.5))
    c.setStrokeColor(accent)
    c.setLineWidth(1.4)
    c.line(center_x - line_half, height - 332, center_x + line_half, height - 332)

    # Achievement statement
    c.setFillColor(muted)
    c.setFont("Helvetica", 11.5)
    c.drawCentredString(
        center_x,
        height - 364,
        "for successfully completing the CyberSafe interactive awareness assessment covering",
    )
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold", 12.5)
    c.drawCentredString(center_x, height - 384, course_title)

    # Score pill badge
    pill_w = 178
    pill_h = 28
    pill_x = center_x - pill_w / 2
    pill_y = height - 432
    c.setFillColor(accent_soft)
    c.setStrokeColor(colors.HexColor("#CFDCD3"))
    c.setLineWidth(0.8)
    c.roundRect(pill_x, pill_y, pill_w, pill_h, radius=14, fill=1, stroke=1)
    c.setFillColor(accent)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawCentredString(center_x, pill_y + 9.5, f"Assessment Score: {score_percentage}%")

    # Footer metadata row (Date | Signature | Verification Code)
    meta_y = 104
    col_left = inner_margin + 46
    col_right = width - inner_margin - 46

    # Left: Issued Date
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(col_left, meta_y + 12, issued_date_str)
    c.setStrokeColor(border)
    c.setLineWidth(0.8)
    c.line(col_left, meta_y + 4, col_left + 150, meta_y + 4)
    c.setFillColor(muted)
    c.setFont("Helvetica", 8.5)
    c.drawString(col_left, meta_y - 10, "DATE ISSUED")

    # Center: Platform Authorization
    c.setFillColor(accent)
    c.setFont("Times-Italic", 15)
    c.drawCentredString(center_x, meta_y + 12, "CyberSafe Education")
    c.setStrokeColor(border)
    c.line(center_x - 86, meta_y + 4, center_x + 86, meta_y + 4)
    c.setFillColor(muted)
    c.setFont("Helvetica", 8.5)
    c.drawCentredString(center_x, meta_y - 10, "PLATFORM DIRECTOR")

    # Right: Certificate ID
    c.setFillColor(ink)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawRightString(col_right, meta_y + 12, certificate_code)
    c.setStrokeColor(border)
    c.line(col_right - 150, meta_y + 4, col_right, meta_y + 4)
    c.setFillColor(muted)
    c.setFont("Helvetica", 8.5)
    c.drawRightString(col_right, meta_y - 10, "VERIFICATION ID")

    # Verification URL footnote
    if verification_url:
        c.setFillColor(colors.HexColor("#999999"))
        c.setFont("Helvetica", 7.8)
        c.drawCentredString(center_x, 66, f"Verify authenticity at {verification_url}")

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer
