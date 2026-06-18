#!/usr/bin/env python3
"""
Generate the Legal Anonymizer first-use PDF guide in English.
"""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable,
)


PRIMARY = HexColor("#17456b")
ACCENT = HexColor("#2878a8")
SUCCESS = HexColor("#1f8a55")
WARNING = HexColor("#b5651d")
DANGER = HexColor("#a13d3d")
BG_LIGHT = HexColor("#f5f7fa")
BG_BLUE = HexColor("#eaf3fa")
BORDER = HexColor("#c7d0d9")
TEXT_DARK = HexColor("#23313f")
TEXT_GRAY = HexColor("#6d7783")


def p(text):
    """Escape plain text for ReportLab Paragraphs while keeping explicit tags."""
    return text


def esc(text):
    return escape(str(text))


def make_styles():
    styles = {}
    styles["title"] = ParagraphStyle(
        "Title",
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=31,
        textColor=PRIMARY,
        alignment=TA_CENTER,
        spaceAfter=5 * mm,
    )
    styles["subtitle"] = ParagraphStyle(
        "Subtitle",
        fontName="Helvetica",
        fontSize=11,
        leading=16,
        textColor=TEXT_GRAY,
        alignment=TA_CENTER,
        spaceAfter=11 * mm,
    )
    styles["h1"] = ParagraphStyle(
        "H1",
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=21,
        textColor=PRIMARY,
        spaceBefore=8 * mm,
        spaceAfter=4 * mm,
    )
    styles["h2"] = ParagraphStyle(
        "H2",
        fontName="Helvetica-Bold",
        fontSize=12.5,
        leading=17,
        textColor=ACCENT,
        spaceBefore=5 * mm,
        spaceAfter=2.5 * mm,
    )
    styles["body"] = ParagraphStyle(
        "Body",
        fontName="Helvetica",
        fontSize=9.6,
        leading=14.3,
        textColor=TEXT_DARK,
        spaceAfter=2.5 * mm,
    )
    styles["small"] = ParagraphStyle(
        "Small",
        parent=styles["body"],
        fontSize=8.5,
        leading=12,
        textColor=TEXT_GRAY,
    )
    styles["bullet"] = ParagraphStyle(
        "Bullet",
        parent=styles["body"],
        leftIndent=6 * mm,
        firstLineIndent=-3 * mm,
        spaceAfter=1.8 * mm,
    )
    styles["code"] = ParagraphStyle(
        "Code",
        fontName="Courier",
        fontSize=8.6,
        leading=12.5,
        textColor=HexColor("#24303a"),
        backColor=BG_LIGHT,
        borderColor=BORDER,
        borderWidth=0.4,
        borderPadding=5,
        leftIndent=3 * mm,
        rightIndent=3 * mm,
        spaceBefore=1 * mm,
        spaceAfter=3 * mm,
    )
    styles["box"] = ParagraphStyle(
        "Box",
        parent=styles["body"],
        leftIndent=3 * mm,
        rightIndent=3 * mm,
        borderPadding=7,
        borderWidth=0.7,
        borderColor=BORDER,
        backColor=BG_LIGHT,
        spaceBefore=2 * mm,
        spaceAfter=4 * mm,
    )
    styles["tip"] = ParagraphStyle(
        "Tip",
        parent=styles["box"],
        textColor=HexColor("#175b39"),
        borderColor=HexColor("#a8d8bd"),
        backColor=HexColor("#eef8f1"),
    )
    styles["warning"] = ParagraphStyle(
        "Warning",
        parent=styles["box"],
        textColor=HexColor("#6f4314"),
        borderColor=HexColor("#e8c58f"),
        backColor=HexColor("#fff6e8"),
    )
    styles["danger"] = ParagraphStyle(
        "Danger",
        parent=styles["box"],
        textColor=HexColor("#7e2828"),
        borderColor=HexColor("#e3b0b0"),
        backColor=HexColor("#fff0f0"),
    )
    styles["footer"] = ParagraphStyle(
        "Footer",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=TEXT_GRAY,
        alignment=TA_CENTER,
    )
    styles["toc"] = ParagraphStyle(
        "TOC",
        fontName="Helvetica",
        fontSize=9.8,
        leading=14,
        textColor=ACCENT,
        spaceAfter=2 * mm,
    )
    return styles


def paragraph(text, styles, style="body"):
    return Paragraph(p(text), styles[style])


def bullet(text, styles):
    return Paragraph("- " + p(text), styles["bullet"])


def code_block(text, styles):
    return Paragraph("<br/>".join(esc(line) for line in text.strip().splitlines()), styles["code"])


def box(text, styles, kind="tip"):
    return Paragraph(p(text), styles[kind])


def table(data, widths, header=True):
    rows = []
    for row_idx, row in enumerate(data):
        cell_style = TABLE_HEADER if header and row_idx == 0 else TABLE_CELL
        rows.append([Paragraph(str(cell), cell_style) for cell in row])
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        style.extend([
            ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ])
    for idx in range(1 if header else 0, len(rows)):
        if idx % 2 == 0:
            style.append(("BACKGROUND", (0, idx), (-1, idx), BG_LIGHT))
    t.setStyle(TableStyle(style))
    return t


TABLE_CELL = ParagraphStyle(
    "TableCell",
    fontName="Helvetica",
    fontSize=8.6,
    leading=11.5,
    textColor=TEXT_DARK,
)

TABLE_HEADER = ParagraphStyle(
    "TableHeader",
    parent=TABLE_CELL,
    fontName="Helvetica-Bold",
    textColor=colors.white,
)


def cover(story, styles):
    story.append(Spacer(1, 22 * mm))
    story.append(Paragraph("Legal Anonymizer", styles["title"]))
    story.append(Paragraph("First Use Guide", styles["title"]))
    story.append(Paragraph(
        "Offline legal-document anonymization for Chinese-English and North American workflows",
        styles["subtitle"],
    ))
    story.append(HRFlowable(width="55%", thickness=1.1, color=ACCENT, spaceAfter=8 * mm))
    story.append(box(
        "<b>Privacy model:</b> documents are processed locally. No document content is uploaded to cloud APIs.",
        styles,
        "tip",
    ))
    story.append(Spacer(1, 5 * mm))
    story.append(table([
        ["Best for", "Legal teams, paralegals, compliance staff, researchers, and solo users"],
        ["Input files", "PDF, scanned PDF with OCR, DOCX/DOC, TXT, Markdown, and common image formats"],
        ["Output files", "TXT, Markdown, DOCX, PDF, plus a JSON mapping file"],
        ["Default coverage", "Names, companies, addresses, phone numbers, emails, IDs, court numbers, amounts, API tokens"],
    ], [38 * mm, 112 * mm], header=False))
    story.append(Spacer(1, 12 * mm))
    story.append(paragraph(
        "Version: generated from the local repository. Review the disclaimer before using the tool on real client or court materials.",
        styles,
        "small",
    ))
    story.append(PageBreak())


def toc(story, styles):
    story.append(Paragraph("Contents", styles["h1"]))
    items = [
        "1. What this tool does",
        "2. Install and start",
        "3. First-launch settings",
        "4. Process a document in the web app",
        "5. OCR for scanned PDFs",
        "6. Output formats and masking strategies",
        "7. North American and bilingual data coverage",
        "8. Command-line examples",
        "9. Mapping files and restore workflow",
        "10. Privacy, security, and offline mode",
        "11. Troubleshooting",
        "12. Known limits",
        "13. Quick checklist",
    ]
    for item in items:
        story.append(Paragraph(item, styles["toc"]))
    story.append(PageBreak())


def section_intro(story, styles):
    story.append(Paragraph("1. What This Tool Does", styles["h1"]))
    story.append(paragraph(
        "Legal Anonymizer detects sensitive information in legal documents and replaces it with placeholders or partial masks. "
        "It is designed for local review workflows where documents must be shared, filed, summarized, or analyzed without exposing personal or confidential information.",
        styles,
    ))
    for item in [
        "Runs on your computer and keeps document content local.",
        "Combines deterministic rules, Chinese NER, and optional local LLM layers.",
        "Preserves layout for DOCX-to-DOCX and PDF-to-PDF redaction whenever possible.",
        "Supports Chinese, English, mixed bilingual filings, and North American legal intake materials.",
    ]:
        story.append(bullet(item, styles))
    story.append(box(
        "<b>Important:</b> this tool is an assistant, not a substitute for legal review. Always inspect the final document before sharing it.",
        styles,
        "warning",
    ))


def section_install(story, styles):
    story.append(Paragraph("2. Install And Start", styles["h1"]))
    story.append(Paragraph("Recommended double-click start", styles["h2"]))
    for item in [
        "Download or clone the project folder.",
        "On Windows, double-click <b>Start Anonymizer.bat</b> or the bundled Chinese-named launcher.",
        "On macOS, double-click the <b>.command</b> launcher. If macOS blocks it, open System Settings, Privacy & Security, then choose Open Anyway.",
        "The first run installs dependencies and prepares local models. Later runs start much faster.",
    ]:
        story.append(bullet(item, styles))
    story.append(Paragraph("Manual start", styles["h2"]))
    story.append(code_block("""
pip install -r requirements.txt
python web_app.py
""", styles))
    story.append(paragraph("Open the browser page shown by the terminal, usually http://127.0.0.1:8080.", styles))


def section_first_launch(story, styles):
    story.append(Paragraph("3. First-Launch Settings", styles["h1"]))
    story.append(paragraph(
        "The launcher may ask whether you want English PII detection support. The default rule layer now covers many English and North American items without a large model, while the optional LLM layer can still help with unusual prose.",
        styles,
    ))
    story.append(table([
        ["Choice", "Use when", "Tradeoff"],
        ["Default local rules", "You process standard legal forms, court letters, contracts, or intake files", "Fast and fully local"],
        ["Chinese NER", "You process Chinese judgments, complaints, contracts, or names with uncommon boundaries", "Downloads a model once"],
        ["English LLM", "You process complex English prose with unusual names or addresses", "Larger first download and slower processing"],
        ["Ollama", "You already run a local model and want another offline detector", "Requires local Ollama setup"],
    ], [33 * mm, 76 * mm, 43 * mm]))
    story.append(box(
        "If you do not know what to choose, start with default local rules plus Chinese NER. Enable the English LLM only when review shows missed English PII.",
        styles,
        "tip",
    ))


def section_web(story, styles):
    story.append(Paragraph("4. Process A Document In The Web App", styles["h1"]))
    steps = [
        ("Upload", "Drag a PDF, DOCX, TXT, Markdown file, or image into the upload area."),
        ("Analyze", "Run analysis first if you want to review findings before generating output."),
        ("Choose options", "Select OCR, detector layers, output formats, and masking strategy."),
        ("Anonymize", "Generate the redacted file and mapping JSON."),
        ("Review", "Open the output and check for missed sensitive information before sharing."),
    ]
    story.append(table([["Step", "What to do"]] + steps, [35 * mm, 117 * mm]))
    story.append(paragraph(
        "For batches, use the batch upload area. The app processes each file and returns a downloadable package with outputs and mapping files.",
        styles,
    ))


def section_ocr(story, styles):
    story.append(Paragraph("5. OCR For Scanned PDFs", styles["h1"]))
    story.append(paragraph(
        "A text-layer PDF can usually be processed without OCR. A scanned PDF is an image of text, so OCR must be enabled before the tool can detect sensitive content.",
        styles,
    ))
    story.append(table([
        ["Input type", "Recommended setting", "Reason"],
        ["Native PDF", "OCR off", "Faster and preserves original PDF structure more accurately"],
        ["Scanned PDF", "OCR on with RapidOCR", "Converts page images into text and character boxes"],
        ["Difficult scan", "Try PaddleOCR", "Can improve results for complex or noisy pages"],
        ["Photos/screenshots", "OCR on", "Image files need OCR to extract text"],
    ], [38 * mm, 52 * mm, 62 * mm]))
    story.append(box(
        "OCR is not perfect. Always review scanned-document output, especially where stamps, signatures, handwriting, or low-resolution scans overlap text.",
        styles,
        "warning",
    ))


def section_outputs(story, styles):
    story.append(Paragraph("6. Output Formats And Masking Strategies", styles["h1"]))
    story.append(table([
        ["Format", "Best use", "Notes"],
        ["PDF", "Court-ready review copies and evidence packets", "PDF-to-PDF redaction tries to preserve layout, stamps, and signatures"],
        ["DOCX", "Editable legal drafts", "DOCX-to-DOCX preserves formatting where possible"],
        ["Markdown", "LLM review, summaries, and notes", "Plain structure and easy diffing"],
        ["TXT", "Fast audit and search", "Smallest and simplest output"],
    ], [28 * mm, 55 * mm, 69 * mm]))
    story.append(Paragraph("Masking strategies", styles["h2"]))
    story.append(bullet("<b>Placeholder:</b> replaces each entity with labels such as [PERSON_1] or [ADDRESS_1].", styles))
    story.append(bullet("<b>Partial:</b> keeps limited digits or characters for reconciliation, such as ***-**-6789.", styles))
    story.append(bullet("<b>Whitebox:</b> for PDF visual redaction when you want blank coverage with no visible placeholder text.", styles))


def section_na(story, styles):
    story.append(Paragraph("7. North American And Bilingual Data Coverage", styles["h1"]))
    story.append(paragraph(
        "The default rule layer now includes common U.S. and Canadian legal-document identifiers, plus context-aware English and romanized Chinese names.",
        styles,
    ))
    story.append(table([
        ["Category", "Examples detected"],
        ["Names", "Jane Miller, John Smith, Jennifer Chen, Li Wei when near legal/contact context"],
        ["Addresses", "U.S. and Canadian street addresses with state/province and ZIP/postal code"],
        ["Identifiers", "SSN, SIN, ITIN, EIN, passport labels, driver license labels"],
        ["Legal numbers", "Case No., Docket No., Court File No., civil action numbers"],
        ["Contact and finance", "North American phone numbers, international +country-code numbers, bank accounts, routing numbers"],
        ["Secrets", "API keys and access tokens such as sk-proj..., GitHub tokens, cloud keys, and labeled tokens"],
    ], [38 * mm, 114 * mm]))
    story.append(box(
        "English names are detected conservatively. The rule looks for legal or contact context to avoid marking ordinary title-cased phrases as people.",
        styles,
        "tip",
    ))


def section_cli(story, styles):
    story.append(Paragraph("8. Command-Line Examples", styles["h1"]))
    examples = [
        ("Analyze only", "python cli.py analyze input.pdf --context"),
        ("Anonymize a PDF", "python cli.py anonymize input.pdf -o output.pdf"),
        ("Scanned PDF with OCR", "python cli.py anonymize scan.pdf -o output.pdf --ocr"),
        ("Generate three formats", "python cli.py anonymize input.pdf -o output -f md,docx,pdf"),
        ("Only redact contact fields", "python cli.py anonymize input.docx -o out.docx --only phone,email,full_address"),
        ("Exclude dates and amounts", "python cli.py anonymize input.pdf -o out.pdf --exclude date,amount"),
        ("Use partial masks", "python cli.py anonymize input.pdf -o out.pdf --mask-strategy partial"),
        ("List supported types", "python cli.py list-types"),
    ]
    for title, command in examples:
        story.append(Paragraph(title, styles["h2"]))
        story.append(code_block(command, styles))


def section_mapping(story, styles):
    story.append(Paragraph("9. Mapping Files And Restore Workflow", styles["h1"]))
    story.append(paragraph(
        "Each anonymization run can create a mapping JSON file. This file links placeholders back to the original sensitive text, which is useful for audit, review, or controlled restoration.",
        styles,
    ))
    for item in [
        "Treat mapping files as sensitive. They contain the original values.",
        "Do not share mapping files with the anonymized document unless the recipient is authorized to see the original data.",
        "Store mapping files in a secure location or delete them after review.",
        "Use the restore page only when you intentionally need to reinsert original values.",
    ]:
        story.append(bullet(item, styles))
    story.append(box(
        "<b>Practical rule:</b> protect the mapping file the same way you protect the source document.",
        styles,
        "danger",
    ))


def section_security(story, styles):
    story.append(Paragraph("10. Privacy, Security, And Offline Mode", styles["h1"]))
    story.append(paragraph(
        "The project is designed for local processing. Optional models download once, then run locally from the model cache.",
        styles,
    ))
    story.append(code_block("""
# Strict offline mode for model-backed runs
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
python web_app.py
""", styles))
    story.append(paragraph("On macOS/Linux shells, use export instead of set.", styles))
    story.append(code_block("""
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
python3 web_app.py
""", styles))
    story.append(box(
        "Local processing reduces exposure, but it does not remove your duty to review, store, transmit, and delete files safely.",
        styles,
        "warning",
    ))


def section_troubleshooting(story, styles):
    story.append(Paragraph("11. Troubleshooting", styles["h1"]))
    story.append(table([
        ["Problem", "What to try"],
        ["The browser did not open", "Open http://127.0.0.1:8080 manually after starting web_app.py."],
        ["A scanned PDF returns little text", "Enable OCR. Try PaddleOCR if RapidOCR misses too much."],
        ["English names are missed", "Check context, add custom entities, or enable the optional English LLM layer."],
        ["PDF output looks different", "PDF-to-PDF preserves layout best. Cross-format output may use a clean legal template."],
        ["The OpenAI switch is hidden", "The first-launch preference disabled that layer. Remove .user_config and start again."],
        ["A model download is slow", "Let the first download finish. Later runs use the local cache."],
    ], [48 * mm, 104 * mm]))


def section_limits(story, styles):
    story.append(Paragraph("12. Known Limits", styles["h1"]))
    for item in [
        "No automated redaction tool can guarantee zero misses.",
        "OCR quality depends on scan resolution, page rotation, stamps, handwriting, and image noise.",
        "Context-aware English name detection is intentionally conservative to reduce false positives.",
        "Very unusual state, court, or agency formats may require custom entities or a new rule.",
        "Whitebox redaction can hide text visually, but final PDFs should still be searched and reviewed.",
    ]:
        story.append(bullet(item, styles))


def section_checklist(story, styles):
    story.append(Paragraph("13. Quick Checklist", styles["h1"]))
    checklist = [
        "Upload the source file.",
        "Enable OCR only for scanned PDFs or images.",
        "Run Analyze and review findings.",
        "Add custom entities for known parties that were missed.",
        "Choose placeholder, partial, or whitebox masking.",
        "Generate the output formats you need.",
        "Open the result and search for names, IDs, addresses, phone numbers, and emails.",
        "Store or delete the mapping JSON according to your privacy policy.",
    ]
    for item in checklist:
        story.append(bullet(item, styles))
    story.append(Spacer(1, 8 * mm))
    story.append(HRFlowable(width="45%", thickness=0.5, color=BORDER, spaceAfter=4 * mm))
    story.append(Paragraph(
        "Generated by Legal Anonymizer. Review before production use.",
        ParagraphStyle(
            "EndNote",
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=TEXT_GRAY,
            alignment=TA_CENTER,
        ),
    ))


def build_story(styles):
    story = []
    cover(story, styles)
    toc(story, styles)

    section_intro(story, styles)
    section_install(story, styles)
    section_first_launch(story, styles)
    story.append(PageBreak())

    section_web(story, styles)
    section_ocr(story, styles)
    section_outputs(story, styles)
    story.append(PageBreak())

    section_na(story, styles)
    section_cli(story, styles)
    story.append(PageBreak())

    section_mapping(story, styles)
    section_security(story, styles)
    story.append(PageBreak())

    section_troubleshooting(story, styles)
    section_limits(story, styles)
    section_checklist(story, styles)
    return story


def draw_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(TEXT_GRAY)
    canvas.drawString(20 * mm, 12 * mm, "Legal Anonymizer - First Use Guide")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


def main():
    output_path = Path(__file__).with_name("First-Use-Guide.pdf")
    styles = make_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        leftMargin=19 * mm,
        rightMargin=19 * mm,
        title="Legal Anonymizer - First Use Guide",
        author="Legal Anonymizer",
        subject="First-use guide for local legal-document anonymization",
    )
    doc.build(build_story(styles), onFirstPage=draw_page, onLaterPages=draw_page)
    print(f"PDF generated successfully: {output_path}")


if __name__ == "__main__":
    main()
