from datetime import datetime
from io import BytesIO
import os
import re
from typing import List, Optional, Tuple
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from .content import resolve_pdf_day_content

BRAND_NAME = "IDESTIN 360"

ACCENT_BLUE = colors.HexColor("#1E3A8A")
ACCENT_BLUE_LIGHT = colors.HexColor("#EFF6FF")
ACCENT_BLUE_BORDER = colors.HexColor("#BFDBFE")
TEXT_DARK = colors.HexColor("#0F172A")
TEXT_MUTED = colors.HexColor("#475569")
SURFACE_HEADER = colors.HexColor("#F1F5F9")
SURFACE_CARD = colors.HexColor("#FFFFFF")
BORDER_LIGHT = colors.HexColor("#CBD5E1")
DIVIDER_THIN = colors.HexColor("#E2E8F0")

PHASE_FOCUS_MAP = {
    1: "Core syntax, fundamentals, problem-solving habits & CS essentials",
    2: "Core domain frameworks, architecture, tooling & engineering patterns",
    3: "End-to-end portfolio projects, testing & production deployment",
    4: "Mock interviews, aptitude drills, resume optimization & HR prep",
}

_FONT_CACHE: Optional[Tuple[str, str, str]] = None


def _resolve_fonts() -> Tuple[str, str, str]:
    """Register Unicode-capable TrueType fonts once (Segoe UI or Arial on Windows, Helvetica fallback)."""
    global _FONT_CACHE
    if _FONT_CACHE is not None:
        return _FONT_CACHE

    candidates = [
        (
            "CPFont",
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\segoeuii.ttf",
            r"C:\Windows\Fonts\segoeuiz.ttf",
        ),
        (
            "CPArial",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\ariali.ttf",
            r"C:\Windows\Fonts\arialbi.ttf",
        ),
    ]
    for family, reg, bold, ital, bi in candidates:
        if os.path.exists(reg) and os.path.exists(bold):
            try:
                pdfmetrics.registerFont(TTFont(family, reg))
                bold_name = f"{family}-Bold"
                pdfmetrics.registerFont(TTFont(bold_name, bold))
                ital_name = f"{family}-Italic" if os.path.exists(ital) else family
                if os.path.exists(ital):
                    pdfmetrics.registerFont(TTFont(ital_name, ital))
                bi_name = f"{family}-BoldItalic" if os.path.exists(bi) else bold_name
                if os.path.exists(bi):
                    pdfmetrics.registerFont(TTFont(bi_name, bi))
                pdfmetrics.registerFontFamily(
                    family,
                    normal=family,
                    bold=bold_name,
                    italic=ital_name,
                    boldItalic=bi_name,
                )
                _FONT_CACHE = (family, bold_name, ital_name)
                return _FONT_CACHE
            except Exception:
                continue

    _FONT_CACHE = ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique")
    return _FONT_CACHE


class _NumberedCanvas(canvas.Canvas):
    """Two-pass PDF canvas rendering consistent running headers and centered 'Page X of Y' footers."""

    def __init__(self, *args, brand_left: str = BRAND_NAME, header_right: str = "", font_reg: str = "Helvetica", font_bold: str = "Helvetica-Bold", **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
        self._brand_left = brand_left
        self._header_right = header_right
        self._font_reg = font_reg
        self._font_bold = font_bold

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total_pages)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages: int):
        page_w, page_h = A4
        margin_x = 16 * mm

        # Running header
        self.saveState()
        self.setFont(self._font_bold, 8)
        self.setFillColor(TEXT_MUTED)
        self.drawString(margin_x, page_h - 11.5 * mm, self._brand_left)

        self.setFont(self._font_reg, 8)
        self.drawRightString(page_w - margin_x, page_h - 11.5 * mm, self._header_right)

        self.setStrokeColor(BORDER_LIGHT)
        self.setLineWidth(0.5)
        self.line(margin_x, page_h - 14 * mm, page_w - margin_x, page_h - 14 * mm)

        # Running footer
        self.line(margin_x, 14 * mm, page_w - margin_x, 14 * mm)
        self.setFont(self._font_reg, 8)
        self.setFillColor(TEXT_MUTED)
        self.drawCentredString(page_w / 2.0, 9.8 * mm, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


class _VectorCheckbox(Flowable):
    """Crisp vector checkbox that never relies on font glyph availability."""

    def __init__(self, checked: bool = False, size: float = 9.5, label: str = ""):
        super().__init__()
        self.checked = bool(checked)
        self.size = size
        self.label = label
        self.font_reg, self.font_bold, _ = _resolve_fonts()
        self.width = size + (len(label) * 4.5 + 6 if label else 0)
        self.height = size + 2

    def draw(self):
        c = self.canv
        c.saveState()
        y0 = 1
        if self.checked:
            c.setFillColor(ACCENT_BLUE)
            c.setStrokeColor(ACCENT_BLUE)
            c.setLineWidth(0.9)
            c.roundRect(0, y0, self.size, self.size, 1.5, stroke=1, fill=1)
            c.setStrokeColor(colors.white)
            c.setLineWidth(1.3)
            p = c.beginPath()
            p.moveTo(self.size * 0.22, y0 + self.size * 0.48)
            p.lineTo(self.size * 0.43, y0 + self.size * 0.26)
            p.lineTo(self.size * 0.78, y0 + self.size * 0.74)
            c.drawPath(p, stroke=1, fill=0)
        else:
            c.setFillColor(colors.white)
            c.setStrokeColor(TEXT_MUTED)
            c.setLineWidth(0.9)
            c.roundRect(0, y0, self.size, self.size, 1.5, stroke=1, fill=1)

        if self.label:
            c.setFont(self.font_reg, 7.8)
            c.setFillColor(TEXT_DARK if self.checked else TEXT_MUTED)
            c.drawString(self.size + 4, y0 + 1.5, self.label)
        c.restoreState()


class _TocMarker(Flowable):
    """Zero-height top-level marker registering clickable TOC entries and PDF bookmarks."""

    def __init__(self, level: int, label: str, key: str):
        super().__init__()
        self.toc_level = level
        self.toc_label = label
        self.toc_key = key
        self.width = 0
        self.height = 0
        self.keepWithNext = True

    def draw(self):
        pass


class _RoadmapDocTemplate(BaseDocTemplate):
    """Multi-build document template recording phase, week, and checklist TOC entries."""

    def __init__(self, filename, **kw):
        super().__init__(filename, **kw)
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="main_frame",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates([PageTemplate(id="A4Portrait", frames=[frame])])

    def afterFlowable(self, flowable):
        if isinstance(flowable, _TocMarker):
            self.canv.bookmarkPage(flowable.toc_key)
            self.canv.addOutlineEntry(
                flowable.toc_label,
                flowable.toc_key,
                level=flowable.toc_level,
                closed=False,
            )
            self.notify("TOCEntry", (flowable.toc_level, flowable.toc_label, self.page, flowable.toc_key))


def _strip_raw_markup(text: str) -> str:
    """Ensure no literal HTML tags or raw entity artifacts appear in rendered PDF text."""
    if not text:
        return ""
    cleaned = str(text)
    cleaned = re.sub(r"</?(?:b|strong|i|em|u|code|br\s*/?|p)>", "", cleaned, flags=re.IGNORECASE)
    cleaned = (
        cleaned.replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
    )
    return re.sub(r"\s+", " ", cleaned).strip()


def _safe(text: str) -> str:
    """Clean raw markup then XML-escape for safe ReportLab Paragraph rendering."""
    return escape(_strip_raw_markup(text))


def _extract_session_guide(days: list, daily_hours: str, skill_level: str) -> Tuple[str, str]:
    """Pull actual session-split and skill-depth notes once from roadmap data (with fallback)."""
    default_hours = {
        "1 Hour": "Compact 60-min sprint: 25m concept, 25m hands-on coding, 10m interview recap.",
        "2 Hours": "Balanced 120-min block: 45m deep study, 55m implementation, 20m interview Q&A.",
        "3 Hours": "Deep 180-min session: 60m theory, 90m coding & mini-build, 30m mock questions.",
        "4+ Hours": "Full immersion: 90m architecture study, 120m+ build & drills, 30m review.",
    }.get(daily_hours, f"Structured {daily_hours} daily study block combining theory, coding, and interview recap.")

    default_level = {
        "Beginner": "Build intuitive mental models from first principles and write clean step-by-step code.",
        "Intermediate": "Focus on production patterns, edge cases, and timed execution speed.",
        "Advanced": "Optimize for scale, architectural tradeoffs, and top-tier product company rigor.",
    }.get(skill_level, "Focus on structured execution and practical mastery.")

    hours_note = ""
    level_note = ""
    for d in days[:3]:
        for obj in getattr(d, "objectives", None) or []:
            s = _strip_raw_markup(obj)
            if not hours_note and re.search(r"\b\d+m\b|\bmin (?:sprint|session|block)\b|Full immersion:", s, re.I):
                hours_note = s
            elif not level_note and (
                "first principles" in s.lower()
                or "production patterns" in s.lower()
                or "architectural tradeoffs" in s.lower()
                or "structured execution" in s.lower()
            ):
                level_note = s
    return hours_note or default_hours, level_note or default_level


def _shorten_topic_ref(text: str, topic: str) -> str:
    if not text or not topic:
        return text
    # Avoid repeating long day titles word-for-word inside every bullet/question
    cleaned = re.sub(re.escape(topic), "this topic", text, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _clean_day_content(
    day,
    domain: str,
    skill_level: str,
    hours_note: str,
    level_note: str,
    used_fields: Optional[dict] = None,
    daily_hours: str = "2 Hours",
    degree: Optional[str] = None,
    duration_days: int = 90,
) -> dict:
    """Validate and clean daily study content for PDF rendering without altering layout."""
    topic = _strip_raw_markup(getattr(day, "topic", "") or f"Day {day.day_number}")
    day_number = int(getattr(day, "day_number", 1) or 1)
    phase_number = int(getattr(day, "phase_number", 1) or 1)

    # 1. Objective (strip global session/level boilerplate first)
    obj_parts: List[str] = []
    for raw_obj in getattr(day, "objectives", None) or []:
        s = _strip_raw_markup(raw_obj)
        if not s or s == hours_note or s == level_note:
            continue
        if re.search(r"\b(?:sprint|session|block|immersion):\s*\d+m", s, re.I):
            continue
        if s in (
            "Build intuitive mental models from first principles and write clean step-by-step code.",
            "Focus on production patterns, edge cases, and timed execution speed.",
            "Optimize for scale, architectural tradeoffs, and top-tier product company rigor.",
            "Focus on structured execution and practical mastery.",
        ):
            continue
        obj_parts.append(s)

    # 2. Practice
    prac_parts: List[str] = []
    for raw_ex in getattr(day, "coding_exercises", None) or []:
        s = _strip_raw_markup(raw_ex)
        if s:
            prac_parts.append(s)

    # 3. Interview Questions
    iq_parts: List[str] = []
    for raw_q in getattr(day, "interview_questions", None) or []:
        s = _strip_raw_markup(raw_q)
        if s:
            iq_parts.append(s)

    # 4. Deliverable (strip 'Day N Deliverable:' prefix if present)
    raw_deliv = _strip_raw_markup(getattr(day, "mini_assignment", "") or "")
    raw_deliv = re.sub(r"^Day\s+\d+\s+Deliverable:\s*", "", raw_deliv, flags=re.I)

    resolved = resolve_pdf_day_content(
        domain=domain,
        topic=topic,
        day_number=day_number,
        phase_number=phase_number,
        skill_level=skill_level,
        daily_hours=daily_hours,
        degree=degree,
        duration_days=duration_days,
        raw_objectives=obj_parts,
        raw_practice=prac_parts,
        raw_questions=iq_parts,
        raw_deliverable=raw_deliv,
        used_fields=used_fields,
    )

    notes = _strip_raw_markup(getattr(day, "user_notes", "") or "")
    return {
        "topic": topic,
        "objectives": resolved["objectives"],
        "practice": resolved["practice"],
        "questions": resolved["questions"],
        "deliverable": resolved["deliverable"],
        "notes": notes,
    }


def _build_day_card(
    day,
    cleaned: dict,
    styles_map: dict,
    content_width: float,
) -> Table:
    """Render a compact, non-splitting Day Block card with checkbox and 4 labelled rows."""
    is_done = bool(getattr(day, "is_completed", False))
    badge_bg = ACCENT_BLUE if not is_done else colors.HexColor("#065F46")

    badge = Table(
        [[Paragraph(f"<b>Day {day.day_number}</b>", styles_map["day_badge"])]],
        colWidths=[18 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), badge_bg),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ("ROUNDEDCORNERS", [3, 3, 3, 3]),
        ]),
    )

    chk = _VectorCheckbox(checked=is_done, size=9.5, label=("Done" if is_done else "Todo"))
    title_para = Paragraph(f"<b>{_safe(cleaned['topic'])}</b>", styles_map["day_title"])

    header_tbl = Table(
        [[badge, title_para, chk]],
        colWidths=[20 * mm, content_width - 42 * mm, 22 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), SURFACE_HEADER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (2, 0), (2, 0), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (0, 0), 5),
            ("LEFTPADDING", (1, 0), (1, 0), 5),
            ("RIGHTPADDING", (2, 0), (2, 0), 6),
        ]),
    )

    obj_text = " ".join(_safe(x) for x in cleaned["objectives"])
    prac_text = " ".join(_safe(x) for x in cleaned["practice"])
    iq_lines = "<br/>".join(f"{i}. {_safe(q)}" for i, q in enumerate(cleaned["questions"], start=1))
    deliv_text = _safe(cleaned["deliverable"])

    label_w = 32 * mm
    val_w = content_width - label_w
    rows = [
        [Paragraph("<b>Objective</b>", styles_map["row_label"]), Paragraph(obj_text, styles_map["row_val"])],
        [Paragraph("<b>Practice</b>", styles_map["row_label"]), Paragraph(prac_text, styles_map["row_val"])],
        [Paragraph("<b>Interview Qs</b>", styles_map["row_label"]), Paragraph(iq_lines, styles_map["row_val"])],
        [Paragraph("<b>Deliverable</b>", styles_map["row_label"]), Paragraph(deliv_text, styles_map["row_val"])],
    ]
    if cleaned["notes"]:
        rows.append([Paragraph("<b>My Notes</b>", styles_map["row_label"]), Paragraph(_safe(cleaned["notes"]), styles_map["row_val"])])

    body_tbl = Table(
        rows,
        colWidths=[label_w, val_w],
        style=TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (0, -1), 6),
            ("RIGHTPADDING", (0, 0), (0, -1), 4),
            ("LEFTPADDING", (1, 0), (1, -1), 6),
            ("RIGHTPADDING", (1, 0), (1, -1), 6),
            ("LINEBELOW", (0, 0), (-1, -2), 0.35, DIVIDER_THIN),
            ("LINEAFTER", (0, 0), (0, -1), 0.35, DIVIDER_THIN),
        ]),
    )

    outer_card = Table(
        [[header_tbl], [body_tbl]],
        colWidths=[content_width],
        style=TableStyle([
            ("NOSPLIT", (0, 0), (-1, -1)),
            ("BOX", (0, 0), (-1, -1), 0.65, BORDER_LIGHT),
            ("BACKGROUND", (0, 0), (-1, -1), SURFACE_CARD),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, BORDER_LIGHT),
        ]),
    )
    return outer_card


def _build_weekly_review_box(week_num: int, styles_map: dict, content_width: float) -> Table:
    chk1 = _VectorCheckbox(checked=False, size=8.5, label="Revised notes")
    chk2 = _VectorCheckbox(checked=False, size=8.5, label="Solved practice")
    chk3 = _VectorCheckbox(checked=False, size=8.5, label="Mock questions")
    title = Paragraph(f"<b>Week {week_num} Review</b>", styles_map["row_label"])
    tbl = Table(
        [[title, chk1, chk2, chk3]],
        colWidths=[content_width * 0.25, content_width * 0.25, content_width * 0.25, content_width * 0.25],
        style=TableStyle([
            ("NOSPLIT", (0, 0), (-1, -1)),
            ("BACKGROUND", (0, 0), (-1, -1), ACCENT_BLUE_LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.5, ACCENT_BLUE_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ]),
    )
    return tbl


def generate_roadmap_pdf(roadmap) -> bytes:
    font_reg, font_bold, font_ital = _resolve_fonts()
    buffer = BytesIO()

    page_w, _ = A4
    margin_x = 16 * mm
    content_width = page_w - 2 * margin_x

    doc = _RoadmapDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=margin_x,
        rightMargin=margin_x,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title=f"{BRAND_NAME} - {roadmap.domain}",
    )

    base_styles = getSampleStyleSheet()
    s = {
        "brand_pill": ParagraphStyle("CPBrand", parent=base_styles["Normal"], fontName=font_bold, fontSize=8.5, textColor=colors.white, alignment=TA_LEFT),
        "cover_title": ParagraphStyle("CPCoverTitle", parent=base_styles["Heading1"], fontName=font_bold, fontSize=22, leading=27, textColor=TEXT_DARK, spaceAfter=4),
        "cover_sub": ParagraphStyle("CPCoverSub", parent=base_styles["Normal"], fontName=font_reg, fontSize=10.5, leading=14, textColor=TEXT_MUTED, spaceAfter=10),
        "sec_head": ParagraphStyle("CPSecHead", parent=base_styles["Heading2"], fontName=font_bold, fontSize=12, leading=16, textColor=ACCENT_BLUE, spaceBefore=6, spaceAfter=5),
        "body": ParagraphStyle("CPBody", parent=base_styles["Normal"], fontName=font_reg, fontSize=9.5, leading=13.5, textColor=TEXT_DARK),
        "body_muted": ParagraphStyle("CPBodyMuted", parent=base_styles["Normal"], fontName=font_reg, fontSize=9, leading=13, textColor=TEXT_MUTED),
        "tbl_head": ParagraphStyle("CPTblHead", parent=base_styles["Normal"], fontName=font_bold, fontSize=8.8, leading=11.5, textColor=colors.white),
        "tbl_cell": ParagraphStyle("CPTblCell", parent=base_styles["Normal"], fontName=font_reg, fontSize=8.8, leading=12, textColor=TEXT_DARK),
        "phase_banner_title": ParagraphStyle("CPPhaseBanner", parent=base_styles["Heading2"], fontName=font_bold, fontSize=12.5, leading=16, textColor=colors.white),
        "phase_banner_sub": ParagraphStyle("CPPhaseBannerSub", parent=base_styles["Normal"], fontName=font_reg, fontSize=9, leading=12, textColor=colors.HexColor("#DBEAFE")),
        "week_head": ParagraphStyle("CPWeekHead", parent=base_styles["Heading3"], fontName=font_bold, fontSize=10, leading=13.5, textColor=ACCENT_BLUE),
        "day_badge": ParagraphStyle("CPDayBadge", parent=base_styles["Normal"], fontName=font_bold, fontSize=8, leading=10, textColor=colors.white, alignment=TA_CENTER),
        "day_title": ParagraphStyle("CPDayTitle", parent=base_styles["Normal"], fontName=font_bold, fontSize=10, leading=13, textColor=TEXT_DARK),
        "row_label": ParagraphStyle("CPRowLabel", parent=base_styles["Normal"], fontName=font_bold, fontSize=8.3, leading=11.5, textColor=TEXT_MUTED),
        "row_val": ParagraphStyle("CPRowVal", parent=base_styles["Normal"], fontName=font_reg, fontSize=8.6, leading=12, textColor=TEXT_DARK),
        "toc_0": ParagraphStyle("CPToc0", parent=base_styles["Normal"], fontName=font_bold, fontSize=9.8, leading=15, textColor=TEXT_DARK, leftIndent=0, spaceBefore=4),
        "toc_1": ParagraphStyle("CPToc1", parent=base_styles["Normal"], fontName=font_reg, fontSize=8.8, leading=13.5, textColor=TEXT_MUTED, leftIndent=12, spaceBefore=1),
    }

    days = sorted(roadmap.days, key=lambda d: d.day_number)
    total_days = roadmap.duration_days or len(days)
    completed_count = sum(1 for d in days if getattr(d, "is_completed", False))
    pct = round((completed_count / total_days) * 100) if total_days else 0

    hours_note, level_note = _extract_session_guide(days, roadmap.daily_hours, roadmap.skill_level)

    created_raw = getattr(roadmap, "created_at", None)
    if isinstance(created_raw, datetime):
        date_str = created_raw.strftime("%Y-%m-%d")
    elif created_raw:
        date_str = str(created_raw)[:10]
    else:
        date_str = datetime.now().strftime("%Y-%m-%d")

    student_name = _strip_raw_markup(
        getattr(roadmap, "student_name", None)
        or (getattr(getattr(roadmap, "user", None), "full_name", None) if "user" in getattr(roadmap, "__dict__", {}) else None)
        or ""
    )

    story = []

    # ---------------- 1. COVER PAGE ----------------
    brand_badge = Table(
        [[Paragraph(f"<b>{escape(BRAND_NAME)}</b>", s["brand_pill"])]],
        colWidths=[42 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), ACCENT_BLUE),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]),
    )
    story.append(brand_badge)
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph(f"{_safe(roadmap.domain)} Placement Roadmap", s["cover_title"]))
    story.append(
        Paragraph(
            f"Progress: <b>{completed_count} / {total_days} days completed</b> ({pct}%)",
            s["cover_sub"],
        )
    )

    meta_pairs = [
        ("Domain", _safe(roadmap.domain), "Duration", f"{total_days} Days"),
        ("Skill Level", _safe(roadmap.skill_level), "Daily Study Hours", _safe(roadmap.daily_hours)),
        ("Degree", _safe(getattr(roadmap, "degree", None) or "General / All Degrees"), "Date Generated", date_str),
    ]
    if student_name:
        meta_pairs.append(("Student", _safe(student_name), "Progress", f"{completed_count} / {total_days} days"))

    summary_rows = []
    for k1, v1, k2, v2 in meta_pairs:
        summary_rows.append([
            Paragraph(f"<b>{k1}</b>", s["row_label"]),
            Paragraph(v1, s["body"]),
            Paragraph(f"<b>{k2}</b>", s["row_label"]),
            Paragraph(v2, s["body"]),
        ])

    summary_card = Table(
        summary_rows,
        colWidths=[28 * mm, 61 * mm, 32 * mm, 57 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), ACCENT_BLUE_LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.75, ACCENT_BLUE_BORDER),
            ("LINEBELOW", (0, 0), (-1, -2), 0.4, ACCENT_BLUE_BORDER),
            ("LINEAFTER", (1, 0), (1, -1), 0.4, ACCENT_BLUE_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]),
    )
    story.append(summary_card)
    story.append(Spacer(1, 5 * mm))

    # ---------------- 2. HOW TO USE THIS ROADMAP (shown once) ----------------
    story.append(Paragraph("How to Use This Roadmap", s["sec_head"]))
    guide_text = (
        f"<b>Daily Session Split:</b> {_safe(hours_note)}<br/>"
        f"<b>Execution Depth ({_safe(roadmap.skill_level)}):</b> {_safe(level_note)}<br/>"
        "<b>Daily Revision Rule:</b> Verify 3 edge cases and write 2 bullet takeaways for revision after every day."
    )
    guide_box = Table(
        [[Paragraph(guide_text, s["body"])]],
        colWidths=[content_width],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), SURFACE_HEADER),
            ("BOX", (0, 0), (-1, -1), 0.6, BORDER_LIGHT),
            ("LINEBEFORE", (0, 0), (0, -1), 2.5, ACCENT_BLUE),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]),
    )
    story.append(guide_box)
    story.append(Spacer(1, 5 * mm))

    # ---------------- 3. PHASE OVERVIEW TABLE ----------------
    # Group days cleanly by phase
    phases_grouped: List[dict] = []
    for d in days:
        pnum = int(getattr(d, "phase_number", 1) or 1)
        pname = _strip_raw_markup(getattr(d, "phase_name", "") or f"Phase {pnum}")
        if not phases_grouped or phases_grouped[-1]["phase_number"] != pnum:
            phases_grouped.append({"phase_number": pnum, "phase_name": pname, "days": [d]})
        else:
            phases_grouped[-1]["days"].append(d)

    story.append(Paragraph("Phase Overview", s["sec_head"]))
    ov_rows = [[
        Paragraph("Phase", s["tbl_head"]),
        Paragraph("Days", s["tbl_head"]),
        Paragraph("Focus", s["tbl_head"]),
        Paragraph("Count", s["tbl_head"]),
    ]]
    for pg in phases_grouped:
        pdays = pg["days"]
        d_start = pdays[0].day_number
        d_end = pdays[-1].day_number
        focus_txt = PHASE_FOCUS_MAP.get(pg["phase_number"], "Structured domain mastery & interview execution")
        ov_rows.append([
            Paragraph(f"<b>Phase 0{pg['phase_number']} — {_safe(pg['phase_name'])}</b>", s["tbl_cell"]),
            Paragraph(f"Days {d_start}–{d_end}", s["tbl_cell"]),
            Paragraph(_safe(focus_txt), s["tbl_cell"]),
            Paragraph(f"{len(pdays)} days", s["tbl_cell"]),
        ])

    ov_table = Table(
        ov_rows,
        colWidths=[52 * mm, 24 * mm, 82 * mm, 20 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ACCENT_BLUE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SURFACE_HEADER]),
            ("GRID", (0, 0), (-1, -1), 0.45, BORDER_LIGHT),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]),
    )
    story.append(ov_table)

    # ---------------- 4. TABLE OF CONTENTS ----------------
    story.append(PageBreak())
    story.append(Paragraph("Table of Contents", s["sec_head"]))
    story.append(Paragraph("Jump directly to any phase, week, or final readiness checklist.", s["body_muted"]))
    story.append(Spacer(1, 3 * mm))

    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [s["toc_0"], s["toc_1"]]
    story.append(toc)

    # ---------------- 5, 6, 7. PHASE SECTIONS, WEEKS, DAY BLOCKS & WEEKLY REVIEWS ----------------
    global_week_counter = 0
    used_pdf_fields = {"o": set(), "p": set(), "q": set(), "d": set(), "suffix": set()}
    for pg in phases_grouped:
        story.append(PageBreak())
        pnum = pg["phase_number"]
        pname = pg["phase_name"]
        pdays = pg["days"]
        d_start = pdays[0].day_number
        d_end = pdays[-1].day_number
        focus_txt = PHASE_FOCUS_MAP.get(pnum, "Focused daily practice & interview preparation")

        toc_phase_label = f"Phase 0{pnum}: {pname} (Days {d_start}–{d_end})"
        phase_banner_para = Paragraph(
            f"<b>PHASE 0{pnum} — {_safe(pname)}</b>",
            s["phase_banner_title"],
        )
        phase_banner = Table(
            [
                [phase_banner_para, Paragraph(f"<b>Days {d_start}–{d_end} ({len(pdays)} days)</b>", ParagraphStyle("PBDay", parent=s["phase_banner_sub"], alignment=TA_RIGHT))],
                [Paragraph(f"Focus: {_safe(focus_txt)}", s["phase_banner_sub"]), ""],
            ],
            colWidths=[content_width * 0.68, content_width * 0.32],
            style=TableStyle([
                ("NOSPLIT", (0, 0), (-1, -1)),
                ("BACKGROUND", (0, 0), (-1, -1), ACCENT_BLUE),
                ("SPAN", (0, 1), (1, 1)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, 0), 6),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 6),
                ("TOPPADDING", (0, 1), (-1, 1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 1),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]),
        )
        phase_banner.keepWithNext = True
        sp_after_phase = Spacer(1, 3.5 * mm)
        sp_after_phase.keepWithNext = True

        story.append(_TocMarker(0, toc_phase_label, f"phase_{pnum}"))
        story.append(phase_banner)
        story.append(sp_after_phase)

        # Split phase days into weeks of up to 7 days
        for w_idx in range(0, len(pdays), 7):
            global_week_counter += 1
            week_days = pdays[w_idx : w_idx + 7]
            w_start = week_days[0].day_number
            w_end = week_days[-1].day_number
            w_label = f"Week {global_week_counter} (Days {w_start}–{w_end})"

            week_para = Paragraph(f"<b>{_safe(w_label)}</b>", s["week_head"])
            week_header_box = Table(
                [[week_para]],
                colWidths=[content_width],
                style=TableStyle([
                    ("NOSPLIT", (0, 0), (-1, -1)),
                    ("BACKGROUND", (0, 0), (-1, -1), ACCENT_BLUE_LIGHT),
                    ("LINEBEFORE", (0, 0), (0, -1), 2.5, ACCENT_BLUE),
                    ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ]),
            )
            week_header_box.keepWithNext = True
            sp_after_week = Spacer(1, 2.5 * mm)
            sp_after_week.keepWithNext = True

            story.append(_TocMarker(1, w_label, f"week_{global_week_counter}"))
            story.append(week_header_box)
            story.append(sp_after_week)

            for day_obj in week_days:
                cleaned = _clean_day_content(
                    day_obj,
                    roadmap.domain,
                    roadmap.skill_level,
                    hours_note,
                    level_note,
                    used_fields=used_pdf_fields,
                    daily_hours=getattr(roadmap, "daily_hours", "2 Hours") or "2 Hours",
                    degree=getattr(roadmap, "degree", None),
                    duration_days=total_days,
                )
                story.append(_build_day_card(day_obj, cleaned, s, content_width))
                story.append(Spacer(1, 3 * mm))

            story.append(_build_weekly_review_box(global_week_counter, s, content_width))
            story.append(Spacer(1, 4.5 * mm))

    # ---------------- 8. FINAL PAGE: PLACEMENT READINESS CHECKLIST ----------------
    story.append(PageBreak())
    story.append(_TocMarker(0, "Placement Readiness Checklist", "readiness_checklist"))
    story.append(Paragraph("<b>Placement Readiness Checklist</b>", s["sec_head"]))
    story.append(
        Paragraph(
            f"Use this final sign-off list before campus interviews for {_safe(roadmap.domain)}.",
            s["body_muted"],
        )
    )
    story.append(Spacer(1, 4 * mm))

    checklist_items = [
        ("DSA & Core Problem Solving", f"Solved daily exercises across Phases 1–2 with edge cases verified ({roadmap.skill_level} pace)."),
        ("Domain Depth & System Design", f"Reviewed architecture patterns, tradeoffs, and failure modes across {roadmap.domain} modules."),
        ("Shipped Capstone Projects", "Completed and documented 2+ portfolio builds (Phase 3) with clear metrics and tests."),
        ("Aptitude & Online Assessments", "Completed timed Quantitative, Logical, and Verbal drills with accuracy > 75%."),
        ("Mock Interviews & HR (STAR)", "Practiced timed mock technical/behavioral rounds and prepared quantified STAR stories."),
        ("ATS Resume & GitHub Polish", "Quantified impact bullets, clean READMEs, and final PDF review ready for recruiters."),
    ]
    chk_rows = [[
        Paragraph("Done", s["tbl_head"]),
        Paragraph("Readiness Area", s["tbl_head"]),
        Paragraph("Completion Standard", s["tbl_head"]),
    ]]
    for area, detail in checklist_items:
        chk_rows.append([
            _VectorCheckbox(checked=(completed_count == total_days and total_days > 0), size=10),
            Paragraph(f"<b>{_safe(area)}</b>", s["tbl_cell"]),
            Paragraph(_safe(detail), s["tbl_cell"]),
        ])

    chk_table = Table(
        chk_rows,
        colWidths=[14 * mm, 52 * mm, content_width - 66 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ACCENT_BLUE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SURFACE_HEADER]),
            ("GRID", (0, 0), (-1, -1), 0.45, BORDER_LIGHT),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]),
    )
    story.append(chk_table)

    header_right = f"{_strip_raw_markup(roadmap.domain)} — {total_days} Days"
    doc.multiBuild(
        story,
        canvasmaker=lambda *args, **kw: _NumberedCanvas(
            *args,
            brand_left=BRAND_NAME,
            header_right=header_right,
            font_reg=font_reg,
            font_bold=font_bold,
            **kw,
        ),
    )
    return buffer.getvalue()
