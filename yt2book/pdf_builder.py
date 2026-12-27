"""Render a structured Book into a styled PDF using ReportLab."""

from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer

from yt2book.formatter import Book


def _add_page_number(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(LETTER[0] - 0.75 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()


def render_book_pdf(book: Book, output_path: str | Path) -> Path:
    """Write the Book to a formatted PDF file and return its path."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(out),
        pagesize=LETTER,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.9 * inch,
        bottomMargin=0.9 * inch,
        title=book.title,
    )

    styles = getSampleStyleSheet()
    cover_title = ParagraphStyle(
        "CoverTitle",
        parent=styles["Title"],
        fontSize=24,
        leading=30,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=16,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=11,
        leading=16,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )
    h1 = ParagraphStyle(
        "ChapterHeading",
        parent=styles["Heading1"],
        fontSize=16,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=12,
        spaceAfter=10,
    )
    body = ParagraphStyle(
        "BookBody",
        parent=styles["Normal"],
        fontSize=11,
        leading=16,
        spaceAfter=10,
    )
    takeaway_style = ParagraphStyle(
        "Takeaway",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        leftIndent=12,
        rightIndent=12,
        textColor=colors.HexColor("#1E3A8A"),
        backColor=colors.HexColor("#EFF6FF"),
        borderPadding=8,
        spaceBefore=6,
        spaceAfter=14,
    )

    story = [
        Spacer(1, 1.5 * inch),
        Paragraph(escape(book.title), cover_title),
        Paragraph(f"Source: {escape(book.source_url)}", subtitle_style),
        Paragraph(f"Chapters: {len(book.chapters)}", subtitle_style),
        PageBreak(),
        Paragraph("Table of Contents", h1),
    ]

    for ch in book.chapters:
        story.append(
            Paragraph(
                f"<b>Chapter {ch.number}</b> — {escape(ch.title)}",
                body,
            )
        )
    story.append(PageBreak())

    for ch in book.chapters:
        story.append(
            Paragraph(
                f"Chapter {ch.number}: {escape(ch.title)}",
                h1,
            )
        )
        if ch.image_path and ch.image_path.exists():
            story.append(Image(str(ch.image_path), width=6.0 * inch, height=3.375 * inch))
            story.append(Spacer(1, 0.15 * inch))
        for para in ch.paragraphs:
            story.append(Paragraph(escape(para), body))
        if ch.takeaway:
            story.append(
                Paragraph(f"<b>Key Takeaway:</b> {escape(ch.takeaway)}", takeaway_style)
            )
        story.append(PageBreak())

    doc.build(story, onFirstPage=_add_page_number, onLaterPages=_add_page_number)
    return out
