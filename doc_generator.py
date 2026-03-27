from pathlib import Path
import json

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
)
from reportlab.lib import colors


OUTPUT_PDF_PATH = "lorem_ipsum.pdf"
MAIN_JSON_PATH = Path("DocumentationStructuredOutline.json")
APPENDIX_JSON_PATH = Path("AppendixReferenceGuide.json")


def load_sections(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        sections = json.load(f)

    if not isinstance(sections, list):
        raise ValueError(f"{json_path} root must be a list of chapter objects")

    for index, section in enumerate(sections, start=1):
        if not isinstance(section, dict):
            raise ValueError(f"{json_path} section {index} must be an object")

        for required_key in ("title", "anchor", "text"):
            if required_key not in section:
                raise ValueError(
                    f"{json_path} section {index} is missing required key: {required_key}"
                )

        if not isinstance(section["text"], list):
            raise ValueError(
                f'{json_path} section {index} field "text" must be a list of strings'
            )

    return sections


def load_all_sections():
    main_sections = load_sections(MAIN_JSON_PATH)
    appendix_sections = load_sections(APPENDIX_JSON_PATH)

    if len(main_sections) < 2:
        raise ValueError(f"{MAIN_JSON_PATH} must contain at least 2 chapters")

    ordered_sections = []
    ordered_sections.extend(main_sections[:2])
    ordered_sections.extend(appendix_sections)
    ordered_sections.extend(main_sections[2:])

    seen_anchors = set()
    for section in ordered_sections:
        anchor = section["anchor"]
        if anchor in seen_anchors:
            raise ValueError(f'Duplicate anchor detected across files: "{anchor}"')
        seen_anchors.add(anchor)

    return ordered_sections


def build_lorem_pdf(output_path=OUTPUT_PDF_PATH):
    sections = load_all_sections()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="Justify",
        parent=styles["BodyText"],
        alignment=TA_JUSTIFY,
        leading=16,
        fontSize=11,
    ))
    styles.add(ParagraphStyle(
        name="TOCEntry",
        parent=styles["BodyText"],
        alignment=TA_LEFT,
        leading=14,
        fontSize=11,
        textColor=colors.blue,
    ))
    styles.add(ParagraphStyle(
        name="SmallBlue",
        parent=styles["BodyText"],
        alignment=TA_LEFT,
        leading=12,
        fontSize=10,
        textColor=colors.blue,
    ))

    lorem_occurrences = []
    lorem_counter = 1
    for section in sections:
        for para_index, para in enumerate(section["text"], start=1):
            if "Lorem" in para:
                lorem_anchor = f"lorem_{lorem_counter}"
                lorem_occurrences.append({
                    "label": f"Occurrence {lorem_counter} in {section['title']} (paragraph {para_index})",
                    "anchor": lorem_anchor,
                    "section_anchor": section["anchor"],
                })
                lorem_counter += 1

    flowables = []

    flowables.append(Paragraph("Table of Contents", styles["Title"]))
    flowables.append(Spacer(1, 18))

    section_toc_data = []
    for i, section in enumerate(sections, start=1):
        link = f'<link href="#{section["anchor"]}">{i}. {section["title"]}</link>'
        section_toc_data.append([Paragraph(link, styles["TOCEntry"])])

    section_toc_table = Table(section_toc_data, colWidths=[450])
    section_toc_table.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    flowables.append(section_toc_table)

    flowables.append(Spacer(1, 24))
    flowables.append(PageBreak())

    flowables.append(Paragraph('Table of Contents: "Lorem" Occurrences', styles["Title"]))
    flowables.append(Spacer(1, 18))

    lorem_toc_data = []
    for item in lorem_occurrences:
        link = f'<link href="#{item["anchor"]}">{item["label"]}</link>'
        lorem_toc_data.append([Paragraph(link, styles["SmallBlue"])])

    lorem_toc_table = Table(lorem_toc_data, colWidths=[450])
    lorem_toc_table.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    flowables.append(lorem_toc_table)
    flowables.append(PageBreak())

    lorem_global_counter = 1
    for section in sections:
        flowables.append(Paragraph(
            f'<a name="{section["anchor"]}"/>{section["title"]}',
            styles["Heading1"]
        ))
        flowables.append(Spacer(1, 12))

        for para in section["text"]:
            if "Lorem" in para:
                lorem_anchor = f"lorem_{lorem_global_counter}"
                para = para.replace("Lorem", f'<a name="{lorem_anchor}"/>Lorem', 1)
                lorem_global_counter += 1

            flowables.append(Paragraph(para, styles["Justify"]))
            flowables.append(Spacer(1, 12))

        flowables.append(PageBreak())

    doc.build(flowables)


if __name__ == "__main__":
    build_lorem_pdf()