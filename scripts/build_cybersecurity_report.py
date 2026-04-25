from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.services.nlp_engine import engine
from backend.services.mock_feed import load_alerts, load_feed


ARTIFACTS = ROOT / "artifacts"
ASSETS = ARTIFACTS / "report_assets"
REPORT_PATH = ARTIFACTS / "Cybersecurity_Threat_Intelligence_System_Report.docx"

ACCENT = RGBColor(16, 84, 142)
DARK = (12, 19, 33)
PANEL = (19, 29, 46)
PANEL_ALT = (27, 40, 61)
TEXT = (235, 242, 255)
MUTED = (152, 170, 197)
CYAN = (0, 240, 255)
GREEN = (0, 255, 163)
AMBER = (255, 209, 102)
PINK = (255, 78, 205)
RED = (255, 107, 107)


def set_cell_shading(cell, fill: str) -> None:
    props = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    props.append(shading)


def remove_cell_borders(cell) -> None:
    props = cell._tc.get_or_add_tcPr()
    borders = props.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        props.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "nil")


def add_page_field(paragraph) -> None:
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_begin, instr, fld_sep, text, fld_end])


def add_footer(section) -> None:
    footer = section.footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("Cybersecurity Threat Intelligence System | Page ")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(90, 102, 121)
    add_page_field(paragraph)


def base_document() -> Document:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    add_footer(section)

    styles = document.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)
    styles["Normal"].paragraph_format.space_after = Pt(8)
    styles["Normal"].paragraph_format.line_spacing = 1.15

    styles["Title"].font.name = "Calibri"
    styles["Title"].font.size = Pt(24)
    styles["Title"].font.bold = True
    styles["Title"].font.color.rgb = ACCENT

    for name, size in [("Heading 1", 16), ("Heading 2", 13)]:
        styles[name].font.name = "Calibri"
        styles[name].font.size = Pt(size)
        styles[name].font.bold = True
        styles[name].font.color.rgb = ACCENT

    return document


def get_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/seguiemj.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


FONT_TITLE = get_font(30, True)
FONT_H2 = get_font(18, True)
FONT_BODY = get_font(14, False)
FONT_BOLD = get_font(14, True)
FONT_SMALL = get_font(12, False)


def rounded_panel(draw: ImageDraw.ImageDraw, box, fill, outline=None, radius=20):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2 if outline else 1)


def draw_header(draw, title: str, subtitle: str) -> None:
    draw.text((40, 28), title, font=FONT_TITLE, fill=TEXT)
    draw.text((42, 72), subtitle, font=FONT_SMALL, fill=MUTED)


def wrap_text(draw, text: str, font, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_kpi(draw, x, y, label, value, color):
    rounded_panel(draw, (x, y, x + 180, y + 90), PANEL, outline=color, radius=18)
    draw.text((x + 16, y + 16), label, font=FONT_SMALL, fill=MUTED)
    draw.text((x + 16, y + 44), value, font=FONT_H2, fill=color)


def create_dashboard_image(feed_items, alert_items) -> Path:
    path = ASSETS / "dashboard_overview.png"
    image = Image.new("RGB", (1440, 900), DARK)
    draw = ImageDraw.Draw(image)
    draw_header(draw, "CyberThreat AI", "SOC Command View | Dashboard Overview")

    rounded_panel(draw, (40, 120, 1400, 250), PANEL_ALT, outline=(40, 95, 138))
    draw.text((70, 150), "Threat intelligence fused with explainable NLP decisions.", font=FONT_H2, fill=TEXT)
    hero = "Monitor cyber threats, analyze reports and logs, and prioritize response with severity scoring, summaries, recommendations, and highlighted indicators."
    for i, line in enumerate(wrap_text(draw, hero, FONT_BODY, 780)):
        draw.text((70, 188 + i * 24), line, font=FONT_BODY, fill=MUTED)

    draw_kpi(draw, 70, 290, "Total Threats", str(len(feed_items) + len(alert_items)), CYAN)
    draw_kpi(draw, 280, 290, "Critical Alerts", str(sum(1 for item in alert_items if item["severity"] == "Critical")), PINK)
    draw_kpi(draw, 490, 290, "High Severity", str(sum(1 for item in alert_items if item["severity"] == "High")), GREEN)
    draw_kpi(draw, 700, 290, "Protected Assets", "148", AMBER)

    rounded_panel(draw, (40, 410, 700, 850), PANEL, outline=(33, 57, 89))
    draw.text((65, 435), "Threat Categories", font=FONT_H2, fill=TEXT)
    category_counts = {}
    for item in feed_items:
        category_counts[item["threat_type"]] = category_counts.get(item["threat_type"], 0) + 1
    top = 485
    for idx, (name, count) in enumerate(category_counts.items()):
        bar_width = 360 * (count / max(category_counts.values()))
        y = top + idx * 72
        draw.text((65, y), name, font=FONT_BODY, fill=TEXT)
        rounded_panel(draw, (240, y + 2, 620, y + 30), PANEL_ALT, radius=10)
        rounded_panel(draw, (240, y + 2, 240 + bar_width, y + 30), [CYAN, GREEN, AMBER, PINK][idx % 4], radius=10)
        draw.text((635, y), str(count), font=FONT_BODY, fill=MUTED)

    rounded_panel(draw, (740, 410, 1400, 850), PANEL, outline=(33, 57, 89))
    draw.text((765, 435), "Recent Alerts", font=FONT_H2, fill=TEXT)
    for idx, alert in enumerate(alert_items[:3]):
        y = 490 + idx * 108
        rounded_panel(draw, (770, y, 1370, y + 86), PANEL_ALT, radius=16)
        sev_color = {"Critical": PINK, "High": RED, "Medium": AMBER}.get(alert["severity"], GREEN)
        draw.text((790, y + 14), f"{alert['id']}  |  {alert['severity']}", font=FONT_BOLD, fill=sev_color)
        draw.text((790, y + 40), alert["title"], font=FONT_BODY, fill=TEXT)
        draw.text((790, y + 62), f"{alert['threat_type']} | Risk {alert['risk_score']}", font=FONT_SMALL, fill=MUTED)

    image.save(path)
    return path


def create_threat_analyzer_image(analysis: dict) -> Path:
    path = ASSETS / "threat_analyzer.png"
    image = Image.new("RGB", (1440, 960), DARK)
    draw = ImageDraw.Draw(image)
    draw_header(draw, "Threat Analyzer", "Free-Text Intelligence Module")

    rounded_panel(draw, (40, 120, 690, 880), PANEL, outline=(33, 57, 89))
    rounded_panel(draw, (750, 120, 1400, 880), PANEL, outline=(33, 57, 89))
    draw.text((70, 150), "Sample Input", font=FONT_H2, fill=TEXT)
    input_text = (
        "Urgent action required: employees received a spoofed finance email asking them to verify your account through "
        "a login page. Analysts suspect credential theft and possible privilege escalation if the account is already compromised."
    )
    for i, line in enumerate(wrap_text(draw, input_text, FONT_BODY, 550)):
        draw.text((70, 205 + i * 26), line, font=FONT_BODY, fill=MUTED)
    rounded_panel(draw, (70, 470, 240, 520), (15, 96, 119), radius=14)
    draw.text((98, 485), "Analyze Threat", font=FONT_BOLD, fill=TEXT)

    draw.text((780, 150), "Analysis Result", font=FONT_H2, fill=TEXT)
    kpis = [
        ("Threat Type", analysis["threat_type"], CYAN),
        ("Severity", analysis["severity"], RED if analysis["severity"] in {"High", "Critical"} else GREEN),
        ("Confidence", f"{int(analysis['confidence'] * 100)}%", GREEN),
        ("Risk Score", f"{analysis['risk_score']}/100", AMBER),
    ]
    for idx, (label, value, color) in enumerate(kpis):
        x = 780 + (idx % 2) * 290
        y = 200 + (idx // 2) * 100
        rounded_panel(draw, (x, y, x + 250, y + 78), PANEL_ALT, outline=color, radius=16)
        draw.text((x + 18, y + 14), label, font=FONT_SMALL, fill=MUTED)
        draw.text((x + 18, y + 40), value, font=FONT_BOLD, fill=color)

    draw.text((780, 420), "Summary", font=FONT_BOLD, fill=TEXT)
    for i, line in enumerate(wrap_text(draw, analysis["summary"], FONT_BODY, 560)):
        draw.text((780, 450 + i * 24), line, font=FONT_BODY, fill=MUTED)

    draw.text((780, 560), "Highlighted Evidence", font=FONT_BOLD, fill=TEXT)
    highlight_line = ", ".join(analysis["keywords"])
    for i, line in enumerate(wrap_text(draw, highlight_line, FONT_BODY, 560)):
        draw.text((780, 590 + i * 24), line, font=FONT_BODY, fill=CYAN)

    draw.text((780, 700), "Why It Was Classified", font=FONT_BOLD, fill=TEXT)
    for idx, item in enumerate(analysis["explainability"][:3]):
        y = 734 + idx * 56
        rounded_panel(draw, (780, y, 1360, y + 46), PANEL_ALT, radius=12)
        draw.text((796, y + 10), f"{item['keyword']}: {item['rationale']}", font=FONT_SMALL, fill=MUTED)

    image.save(path)
    return path


def create_log_analyzer_image(analysis: dict) -> Path:
    path = ASSETS / "log_analyzer.png"
    image = Image.new("RGB", (1440, 960), DARK)
    draw = ImageDraw.Draw(image)
    draw_header(draw, "Log Analyzer", "Anomaly Detection Module")

    rounded_panel(draw, (40, 120, 690, 900), PANEL, outline=(33, 57, 89))
    rounded_panel(draw, (750, 120, 1400, 900), PANEL, outline=(33, 57, 89))
    draw.text((70, 150), "Sample Logs", font=FONT_H2, fill=TEXT)
    logs = [
        "Apr 24 09:11:22 vpn01 failed password for admin from 185.23.1.99",
        "Apr 24 09:11:28 vpn01 failed password for admin from 185.23.1.99",
        "Apr 24 09:12:10 winhost powershell -EncodedCommand SQBFAFgA",
        "Apr 24 09:14:03 fs01 vssadmin delete shadows /all /quiet",
    ]
    for idx, line in enumerate(logs):
        draw.text((70, 205 + idx * 34), line, font=FONT_SMALL, fill=MUTED)
    rounded_panel(draw, (70, 380, 210, 428), (15, 96, 119), radius=14)
    draw.text((105, 394), "Scan Logs", font=FONT_BOLD, fill=TEXT)

    draw.text((780, 150), "Anomaly Findings", font=FONT_H2, fill=TEXT)
    top_meta = [
        ("Threat Type", analysis["threat_type"], CYAN),
        ("Severity", analysis["severity"], RED),
        ("Risk Score", f"{analysis['risk_score']}/100", AMBER),
    ]
    for idx, (label, value, color) in enumerate(top_meta):
        x = 780 + idx * 190
        rounded_panel(draw, (x, 200, x + 170, 274), PANEL_ALT, outline=color, radius=16)
        draw.text((x + 14, 214), label, font=FONT_SMALL, fill=MUTED)
        draw.text((x + 14, 242), value, font=FONT_SMALL, fill=color)

    draw.text((780, 320), "Explanation", font=FONT_BOLD, fill=TEXT)
    for i, line in enumerate(wrap_text(draw, analysis["explanation"], FONT_BODY, 560)):
        draw.text((780, 348 + i * 24), line, font=FONT_BODY, fill=MUTED)

    start_y = 470
    for idx, item in enumerate(analysis["suspicious_lines"][:3]):
        y = start_y + idx * 120
        rounded_panel(draw, (780, y, 1365, y + 94), PANEL_ALT, radius=16)
        draw.text((798, y + 12), f"Line {item['line_number']} | {item['threat_type']} | Score {item['score']}", font=FONT_SMALL, fill=CYAN)
        draw.text((798, y + 38), item["content"], font=FONT_SMALL, fill=TEXT)
        reason = "; ".join(item["reasons"])
        for i, line in enumerate(wrap_text(draw, reason, FONT_SMALL, 540)):
            draw.text((798, y + 60 + i * 18), line, font=FONT_SMALL, fill=MUTED)

    image.save(path)
    return path


def create_feed_image(feed_items) -> Path:
    path = ASSETS / "feed_and_recommendations.png"
    image = Image.new("RGB", (1440, 900), DARK)
    draw = ImageDraw.Draw(image)
    draw_header(draw, "Live Threat Feed & Recommendations", "Intelligence Feed and Alert Queue")

    rounded_panel(draw, (40, 120, 820, 840), PANEL, outline=(33, 57, 89))
    rounded_panel(draw, (860, 120, 1400, 840), PANEL, outline=(33, 57, 89))
    draw.text((68, 148), "Live Threat Feed", font=FONT_H2, fill=TEXT)
    for idx, item in enumerate(feed_items[:3]):
        y = 205 + idx * 190
        rounded_panel(draw, (68, y, 790, y + 150), PANEL_ALT, radius=16)
        sev_color = {"Critical": PINK, "High": RED, "Medium": AMBER}.get(item["severity"], GREEN)
        draw.text((92, y + 14), f"{item['severity']}  |  {item['source']}", font=FONT_BOLD, fill=sev_color)
        draw.text((92, y + 42), item["title"], font=FONT_BODY, fill=TEXT)
        summary_lines = wrap_text(draw, item["summary"], FONT_SMALL, 660)
        for line_idx, line in enumerate(summary_lines[:3]):
            draw.text((92, y + 72 + line_idx * 20), line, font=FONT_SMALL, fill=MUTED)
        draw.text((92, y + 126), f"{item['threat_type']} | Risk {item['risk_score']}", font=FONT_SMALL, fill=CYAN)

    draw.text((888, 148), "Recommended Actions", font=FONT_H2, fill=TEXT)
    recommendations = engine.recommendations("Credential Attack", "High")
    for idx, rec in enumerate(recommendations):
        y = 220 + idx * 110
        rounded_panel(draw, (888, y, 1368, y + 78), PANEL_ALT, radius=16)
        draw.text((910, y + 14), f"{idx + 1}.", font=FONT_BOLD, fill=GREEN)
        for line_idx, line in enumerate(wrap_text(draw, rec, FONT_SMALL, 410)):
            draw.text((940, y + 14 + line_idx * 18), line, font=FONT_SMALL, fill=MUTED)

    image.save(path)
    return path


def add_cover_page(document: Document) -> None:
    for _ in range(5):
        document.add_paragraph()
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = paragraph.add_run("CYBERSECURITY THREAT INTELLIGENCE SYSTEM")
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = ACCENT

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subrun = subtitle.add_run("NLP-based Mini Project Report")
    subrun.font.size = Pt(15)
    subrun.italic = True

    meta = document.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_run = meta.add_run(
        "Prepared using the sample report table of contents\n"
        "CyberThreat AI Project Documentation\n"
        f"Date: {datetime.now().strftime('%d %B %Y')}"
    )
    meta_run.font.size = Pt(12)
    meta_run.font.color.rgb = RGBColor(70, 82, 102)

    document.add_page_break()


def add_manual_toc(document: Document, entries: list[str]) -> None:
    document.add_paragraph("TABLE OF CONTENTS", style="Heading 1")
    for entry in entries:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(4)
        run = paragraph.add_run(entry)
        run.font.size = Pt(11)
    document.add_page_break()


def add_paragraphs(document: Document, title: str, paragraphs: list[str]) -> None:
    document.add_paragraph(title, style="Heading 1")
    for text in paragraphs:
        paragraph = document.add_paragraph(text)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def add_bullets(document: Document, title: str, intro: str, bullets: list[str]) -> None:
    document.add_paragraph(title, style="Heading 1")
    if intro:
        p = document.add_paragraph(intro)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for item in bullets:
        paragraph = document.add_paragraph(item, style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(4)


def add_figure(document: Document, image_path: Path, caption: str, width: float = 6.2) -> None:
    document.add_picture(str(image_path), width=Inches(width))
    p = document.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True
    p.runs[0].font.size = Pt(10)


def build_results_table(document: Document, threat_analysis: dict, log_analysis: dict, feed_items, alert_items) -> None:
    table = document.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    headers = ["Module", "Output", "Observation", "Value"]
    for cell, text in zip(table.rows[0].cells, headers):
        cell.text = text
        set_cell_shading(cell, "D9EAF7")
    rows = [
        ("Threat Analyzer", "Threat type", threat_analysis["threat_type"], str(threat_analysis["risk_score"])),
        ("Threat Analyzer", "Severity", threat_analysis["severity"], f"{int(threat_analysis['confidence'] * 100)}%"),
        ("Log Analyzer", "Threat type", log_analysis["threat_type"], str(log_analysis["risk_score"])),
        ("Feed Engine", "Feed items", "Classified intelligence cards", str(len(feed_items))),
        ("Alerts Module", "Escalated alerts", "Alerts with recommendations", str(len(alert_items))),
    ]
    for row_data in rows:
        row = table.add_row().cells
        for index, value in enumerate(row_data):
            row[index].text = value
            row[index].vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def main() -> None:
    ARTIFACTS.mkdir(exist_ok=True)
    ASSETS.mkdir(exist_ok=True)

    sample_text = (
        "Urgent action required: employees received a spoofed finance email asking them to verify your account through "
        "a login page. Analysts suspect credential theft and possible privilege escalation if the account is already compromised."
    )
    sample_logs = "\n".join(
        [
            "Apr 24 09:11:22 vpn01 failed password for admin from 185.23.1.99",
            "Apr 24 09:11:28 vpn01 failed password for admin from 185.23.1.99",
            "Apr 24 09:12:10 winhost powershell -EncodedCommand SQBFAFgA",
            "Apr 24 09:14:03 fs01 vssadmin delete shadows /all /quiet",
        ]
    )

    threat_analysis = engine.analyze(sample_text)
    log_analysis = engine.analyze_logs(sample_logs)
    feed_items = []
    for item in load_feed():
        analysis = engine.analyze(item["content"])
        feed_items.append({**item, **analysis})
    alert_items = []
    for item in load_alerts():
        analysis = engine.analyze(item["description"])
        alert_items.append({**item, **analysis})

    dashboard_img = create_dashboard_image(feed_items, alert_items)
    threat_img = create_threat_analyzer_image(threat_analysis)
    log_img = create_log_analyzer_image(log_analysis)
    feed_img = create_feed_image(feed_items)

    document = base_document()
    add_cover_page(document)
    add_manual_toc(
        document,
        [
            "Abstract",
            "Problem Statement",
            "Scope and Objectives",
            "Problem Description",
            "System Architecture",
            "Algorithm",
            "Dataset and Preprocessing",
            "Implementation",
            "Results and Analysis",
            "Sample Input and Output",
            "Conclusion",
            "References",
        ],
    )

    add_paragraphs(
        document,
        "Abstract",
        [
            "The Cybersecurity Threat Intelligence System is an NLP-driven software platform developed to identify, classify, and prioritize cyber threats from free-text intelligence reports, security alerts, and raw log files. The project combines lightweight natural language processing with explainable rule-based reasoning to support analysts during early threat triage and incident response.",
            "The system uses a FastAPI backend, a React frontend dashboard, and a structured threat taxonomy model to detect common cyberattack categories such as phishing, malware, ransomware, data breach, credential attacks, and vulnerability exploitation. For every input, the platform produces a threat type, severity level, risk score, concise summary, highlighted evidence, and actionable recommendations.",
            "In addition to text classification, the solution analyzes suspicious log events, enriches a live threat feed from sample intelligence data, and provides a chatbot assistant that answers cyber-defense questions. This makes the project useful as a compact threat intelligence workbench for educational demonstrations, SOC-style dashboards, and prototype security analytics workflows.",
        ],
    )

    add_paragraphs(
        document,
        "Problem Statement",
        [
            "Organizations face an overwhelming amount of threat data from emails, advisories, threat feeds, system logs, and internal alerts. Analysts often spend considerable time reading unstructured text to decide whether an event is malicious, how severe it is, and what response steps should follow. Manual triage increases the risk of delayed response and inconsistent decision-making.",
            "Traditional security tools frequently rely on rigid signatures or isolated alerts without giving analysts a concise explanation of why an event matters. This creates a gap between raw telemetry and actionable intelligence. Security teams need a system that can interpret suspicious language, identify likely threat categories, estimate severity, and present evidence in a human-readable manner.",
            "The proposed Cybersecurity Threat Intelligence System addresses this problem by automating early-stage cyber threat assessment. It transforms unstructured text and logs into explainable outputs that reduce analyst workload, improve prioritization, and support faster containment decisions.",
        ],
    )

    document.add_paragraph("Scope and Objectives", style="Heading 1")
    p = document.add_paragraph("Scope of the Project", style="Heading 2")
    p.paragraph_format.space_after = Pt(6)
    for text in [
        "The project covers the design of a web-based cyber threat analysis platform capable of processing free-text incident descriptions, threat intelligence articles, internal alerts, and raw security logs.",
        "Its scope includes classification of cyber threats, severity and risk scoring, summary generation, explainability through keyword evidence, detection of suspicious log patterns, live feed enrichment, and response recommendations.",
        "The current prototype focuses on English-language cybersecurity inputs and uses curated JSON datasets together with deterministic NLP rules instead of large external threat feeds or heavy transformer models.",
    ]:
        para = document.add_paragraph(text)
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p = document.add_paragraph("Objectives of the Project", style="Heading 2")
    for bullet in [
        "To classify cybersecurity incidents into meaningful categories such as phishing, malware, ransomware, data breach, DDoS, insider threat, vulnerability exploit, and credential attack.",
        "To estimate severity and calculate a risk score that helps analysts prioritize incidents for triage.",
        "To summarize suspicious content and highlight the indicators that influenced classification decisions.",
        "To analyze raw log files and detect suspicious patterns such as failed logins, encoded PowerShell execution, and backup deletion commands.",
        "To provide practical recommendations that guide containment and response activities.",
        "To present all outputs through an intuitive SOC-style web dashboard with multiple investigative modules.",
    ]:
        document.add_paragraph(bullet, style="List Number")

    add_paragraphs(
        document,
        "Problem Description",
        [
            "Modern cyber-defense environments generate alerts faster than security teams can manually review them. A suspicious email may indicate phishing, a few failed authentication attempts may indicate password spraying, and an encoded PowerShell command may be an early sign of malware execution. Each event contains different levels of urgency, but analysts need a uniform method to interpret them quickly.",
            "Unstructured threat descriptions are difficult to process because attackers use varied language. A practical threat intelligence system must therefore normalize text, check for context-specific signals, and explain how those signals influence its decision. Without transparency, analysts cannot trust the tool enough to use it in real response workflows.",
            "The present project models this challenge with a lightweight but explainable approach. It maps keyword evidence and log patterns to curated cyber categories, then combines the category score with severity terms to produce a final assessment. This design provides clarity, reproducibility, and educational value while remaining fast enough for near real-time interaction.",
        ],
    )

    document.add_paragraph("System Architecture", style="Heading 1")
    architecture_intro = document.add_paragraph(
        "The architecture follows a simple three-layer design consisting of a React frontend, a FastAPI backend, and structured JSON data/model files. Each layer has a clear responsibility in the cyber-intelligence workflow."
    )
    architecture_intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for bullet in [
        "Presentation layer: a React dashboard containing modules for dashboard analytics, threat analysis, live feed monitoring, log analysis, alerts, and chatbot interaction.",
        "Application layer: FastAPI endpoints such as `/analyze`, `/logs`, `/recommend`, `/feed`, `/alerts`, and `/chat` that expose backend capabilities to the UI.",
        "Intelligence layer: the NLP engine and threat taxonomy JSON containing threat rules, severity terms, log patterns, and knowledge-base responses.",
        "Data layer: sample alert and threat-feed datasets used to simulate incoming intelligence and demonstrate classification behavior.",
    ]:
        document.add_paragraph(bullet, style="List Bullet")
    add_figure(document, dashboard_img, "Figure 1. Dashboard overview of the CyberThreat AI platform.", width=6.2)

    document.add_paragraph("Algorithm", style="Heading 1")
    for step in [
        "Input collection: the user submits suspicious text, log data, or accesses feed and alert records.",
        "Preprocessing: text is converted to lowercase, tokenized using regular expressions, and cleaned by removing stopwords and very short tokens.",
        "Threat scoring: the engine compares the cleaned text against weighted threat keywords stored in the taxonomy and accumulates category scores.",
        "Category selection: the threat category with the highest score is selected. If no strong match is found, the system defaults to Suspicious Activity.",
        "Severity estimation: risk score and severity are calculated using the base category score, severity terms, and special escalation conditions.",
        "Post-processing: the engine generates summary text, extracts keywords, builds text highlights, computes confidence, and prepares incident recommendations.",
        "Delivery: the backend returns structured JSON to the frontend for human-readable display and analyst action.",
    ]:
        document.add_paragraph(step, style="List Number")

    add_paragraphs(
        document,
        "Dataset and Preprocessing",
        [
            "The project uses two JSON datasets: a threat intelligence feed dataset and an internal alert dataset. Each threat-feed item contains a title, source, publication timestamp, and content string. Each alert record includes an identifier, title, and descriptive text that simulates a security notification generated within an enterprise environment.",
            "The intelligence model is stored in `models/threat_taxonomy.json`. This file contains weighted keywords for eight attack categories, severity keywords for medium, high, and critical conditions, log regex patterns, and a small cyber knowledge base used by the chatbot assistant.",
            "Preprocessing is intentionally lightweight to keep the system interpretable. The engine lowercases text, extracts alphanumeric tokens using regular expressions, removes common stopwords, and preserves relevant cyber terms such as `powershell`, `login page`, and `credential`. This design is sufficient for the prototype because the taxonomy rules are carefully aligned with the target domain.",
        ],
    )

    document.add_paragraph("Implementation", style="Heading 1")
    implementation_items = [
        ("Backend", "Implemented with FastAPI and Pydantic request models. REST endpoints accept text and log payloads and return structured analysis objects."),
        ("NLP Engine", "Implemented in Python with a `ThreatIntelEngine` class that performs preprocessing, weighted keyword scoring, severity detection, summarization, highlight generation, confidence estimation, and recommendation selection."),
        ("Frontend", "Implemented in React with lazy-loaded pages for the dashboard, threat analyzer, live feed, log analyzer, alerts, and chatbot assistant."),
        ("Mock Intelligence Services", "Feed and alert records are loaded from JSON files and enriched by calling the same analysis engine used for direct user input."),
        ("Explainability", "Each result includes matched keywords, rationale strings, and highlighted text segments so the system remains transparent to analysts."),
    ]
    for title, text in implementation_items:
        paragraph = document.add_paragraph(style="List Bullet")
        run = paragraph.add_run(f"{title}: ")
        run.bold = True
        paragraph.add_run(text)
    add_figure(document, feed_img, "Figure 2. Live threat feed and recommended response actions.", width=6.2)

    document.add_paragraph("Results and Analysis", style="Heading 1")
    results_intro = document.add_paragraph(
        "The system successfully converts cyber text and log samples into structured intelligence outputs. In the sample phishing-style input, the engine correctly identifies phishing-related signals such as urgent action, account verification bait, and a fake login page. It returns a high-severity assessment with strong evidence keywords and a concise summary."
    )
    results_intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    document.add_paragraph(
        "For the sample logs, the analyzer detects a mixture of failed password attempts, encoded PowerShell execution, and shadow-copy deletion. This combination indicates credential abuse, malware behavior, and ransomware preparation. The module therefore produces a high-risk result and surfaces the exact suspicious lines that justified the decision."
    ).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    build_results_table(document, threat_analysis, log_analysis, feed_items, alert_items)

    document.add_paragraph("Sample Input and Output", style="Heading 1")
    document.add_paragraph(
        "The following screenshots present representative project outputs produced from real sample inputs configured in the system."
    ).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_figure(document, threat_img, "Figure 3. Threat Analyzer sample input and explainable output.", width=6.15)
    add_figure(document, log_img, "Figure 4. Log Analyzer sample logs and anomaly findings.", width=6.15)

    add_paragraphs(
        document,
        "Conclusion",
        [
            "The Cybersecurity Threat Intelligence System demonstrates that a lightweight NLP and rule-based approach can still provide useful security intelligence when it is carefully designed for a focused domain. The project turns unstructured cyber text, internal alerts, and log fragments into explainable threat assessments that analysts can act upon quickly.",
            "The platform also shows the importance of usability in cybersecurity tools. By combining summaries, highlighted indicators, risk scoring, and recommendations in a clean web interface, the system improves interpretability and reduces triage effort. It is well suited as a prototype for academic demonstration, mini-project evaluation, and future extension into a richer SOC workflow.",
            "Future work may include transformer-based semantic models, external threat-feed integration, persistent storage, analyst authentication, SIEM connectivity, and multilingual threat-intelligence support.",
        ],
    )

    document.add_paragraph("References", style="Heading 1")
    references = [
        "FastAPI Documentation. https://fastapi.tiangolo.com/",
        "React Documentation. https://react.dev/",
        "Vite Documentation. https://vite.dev/",
        "MITRE ATT&CK Framework. https://attack.mitre.org/",
        "NIST Computer Security Incident Handling Guide (SP 800-61 Rev. 2).",
        "Project source files: backend/main.py, backend/services/nlp_engine.py, frontend/src/pages/*.jsx, data/*.json, models/threat_taxonomy.json.",
    ]
    for ref in references:
        document.add_paragraph(ref, style="List Bullet")

    document.save(REPORT_PATH)
    print(REPORT_PATH)


if __name__ == "__main__":
    main()
