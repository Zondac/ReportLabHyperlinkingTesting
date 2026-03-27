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


def build_lorem_pdf(output_path="lorem_ipsum.pdf"):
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

    sections = [
        {
            "title": "Introduction",
            "anchor": "intro",
            "text": [
                "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed non risus.",
                "Suspendisse lectus tortor, dignissim sit amet, adipiscing nec, ultricies sed, dolor.",
            ],
        },
        {
            "title": "Main Content",
            "anchor": "main_content",
            "text": [
                "Cras elementum ultrices diam. Maecenas ligula massa, varius a, semper congue, euismod non, mi.",
                "Proin porttitor, orci nec nonummy molestie, enim est eleifend mi, non fermentum diam nisl sit amet erat.",
                "Lorem ipsum dolor sit amet again, to create another clickable Lorem entry.",
            ],
        },
        {
            "title": "Conclusion",
            "anchor": "conclusion",
            "text": [
                "Duis arcu massa, scelerisque vitae, consequat in, pretium a, enim.",
                "Lorem ipsum dolor sit amet once more for the Lorem index.",
            ],
        },
    ]

    # Collect every Lorem occurrence
    lorem_occurrences = []
    lorem_counter = 1
    for section_index, section in enumerate(sections, start=1):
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

    # First TOC: sections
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

    # Second TOC: every Lorem occurrence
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

    # Content sections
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
                # Put the anchor right before the paragraph containing Lorem
                para = para.replace("Lorem", f'<a name="{lorem_anchor}"/>Lorem', 1)
                lorem_global_counter += 1

            flowables.append(Paragraph(para, styles["Justify"]))
            flowables.append(Spacer(1, 12))

        flowables.append(PageBreak())

    doc.build(flowables)


if __name__ == "__main__":
    build_lorem_pdf()