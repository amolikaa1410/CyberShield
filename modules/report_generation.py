
import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import datetime

from database.db import get_connection

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


# -----------------------------------------
# 1. FETCH DATABASE INFORMATION
# -----------------------------------------

def fetch_report_data():

    conn = get_connection()

    assets = pd.read_sql_query(
        "SELECT * FROM assets ORDER BY asset_id",
        conn
    )

    risks = pd.read_sql_query("""
        SELECT
            r.risk_id,
            a.asset_name,
            r.threat,
            r.vulnerability,
            r.likelihood,
            r.impact,
            r.risk_score,
            r.risk_level,
            r.status
        FROM risks r
        LEFT JOIN assets a
        ON r.asset_id = a.asset_id
        ORDER BY r.risk_score DESC
    """, conn)

    try:
        treatments = pd.read_sql_query("""
            SELECT
                t.treatment_id,
                a.asset_name,
                r.threat,
                t.recommendation,
                t.status,
                t.completion_date
            FROM treatments t
            JOIN risks r ON t.risk_id = r.risk_id
            LEFT JOIN assets a ON r.asset_id = a.asset_id
            ORDER BY t.treatment_id
        """, conn)

    except Exception:
        treatments = pd.DataFrame(
            columns=[
                "treatment_id",
                "asset_name",
                "threat",
                "recommendation",
                "status",
                "completion_date"
            ]
        )

    conn.close()

    return assets, risks, treatments


# -----------------------------------------
# 2. PDF TABLE HELPER
# -----------------------------------------

def create_pdf_table(data, widths=None):

    table = Table(
        data,
        colWidths=widths,
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEADING", (0, 0), (-1, -1), 11),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#EFF4F9")
        ]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
    ]))

    return table


# -----------------------------------------
# 3. GENERATE PDF REPORT
# -----------------------------------------

def generate_pdf_report(institution_name):

    assets, risks, treatments = fetch_report_data()

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=24,
        leading=30,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=12
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#475569"),
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D"),
        fontSize=14,
        leading=18,
        spaceBefore=12,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=7
    )

    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9,
        wordWrap="CJK"
    )

    elements = []

    total_assets = len(assets)
    total_risks = len(risks)

    high = (
        len(risks[risks["risk_level"] == "High"])
        if total_risks else 0
    )

    medium = (
        len(risks[risks["risk_level"] == "Medium"])
        if total_risks else 0
    )

    low = (
        len(risks[risks["risk_level"] == "Low"])
        if total_risks else 0
    )

    generated_on = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    # COVER PAGE

    elements.append(Spacer(1, 35 * mm))

    elements.append(
        Paragraph("CYBERSHIELD", title_style)
    )

    elements.append(
        Paragraph(
            "Cyber Risk Management System",
            subtitle_style
        )
    )

    elements.append(Spacer(1, 10 * mm))

    elements.append(
        Paragraph(
            "CYBERSECURITY RISK ASSESSMENT REPORT",
            heading_style
        )
    )

    elements.append(
        Paragraph(
            f"<b>Institution:</b> {institution_name}",
            body_style
        )
    )

    elements.append(
        Paragraph(
            f"<b>Generated on:</b> {generated_on}",
            body_style
        )
    )

    elements.append(
        Paragraph(
            "<b>Project:</b> SDG 4 – Quality Education",
            body_style
        )
    )

    elements.append(Spacer(1, 10 * mm))

    elements.append(
        Paragraph(
            "Promoting secure digital learning environments "
            "through cybersecurity risk identification, "
            "assessment and mitigation.",
            body_style
        )
    )

    elements.append(PageBreak())

    # EXECUTIVE SUMMARY

    elements.append(
        Paragraph("1. Executive Summary", heading_style)
    )

    elements.append(
        Paragraph(
            "This report presents the cybersecurity risk "
            "assessment of the digital assets registered "
            "in CyberShield. It summarises identified threats, "
            "vulnerabilities, risk scores and mitigation "
            "activities for the institution.",
            body_style
        )
    )

    summary_data = [
        ["Metric", "Count"],
        ["Total Registered Assets", str(total_assets)],
        ["Total Identified Risks", str(total_risks)],
        ["High Risks", str(high)],
        ["Medium Risks", str(medium)],
        ["Low Risks", str(low)],
        ["Mitigation Treatments", str(len(treatments))]
    ]

    elements.append(
        create_pdf_table(
            summary_data,
            [100 * mm, 55 * mm]
        )
    )

    elements.append(Spacer(1, 8 * mm))

    # ASSET INVENTORY

    elements.append(
        Paragraph("2. Institutional Asset Inventory", heading_style)
    )

    if assets.empty:

        elements.append(
            Paragraph("No registered assets found.", body_style)
        )

    else:

        asset_data = [[
            "ID",
            "Asset Name",
            "Category",
            "Department",
            "Criticality"
        ]]

        for _, row in assets.iterrows():

            asset_data.append([
                str(row["asset_id"]),
                Paragraph(str(row["asset_name"]), cell_style),
                Paragraph(str(row["category"]), cell_style),
                Paragraph(str(row["department"]), cell_style),
                str(row["criticality"])
            ])

        elements.append(
            create_pdf_table(
                asset_data,
                [12 * mm, 42 * mm, 32 * mm, 37 * mm, 30 * mm]
            )
        )

    elements.append(PageBreak())

    # RISK ASSESSMENT

    elements.append(
        Paragraph("3. Cybersecurity Risk Register", heading_style)
    )

    elements.append(
        Paragraph(
            "Risk scores are calculated using the formula: "
            "Likelihood × Impact. Scores range from 1 to 25.",
            body_style
        )
    )

    if risks.empty:

        elements.append(
            Paragraph("No identified risks found.", body_style)
        )

    else:

        risk_data = [[
            "ID",
            "Asset",
            "Threat",
            "Vulnerability",
            "Score",
            "Level"
        ]]

        for _, row in risks.iterrows():

            risk_data.append([
                str(row["risk_id"]),
                Paragraph(str(row["asset_name"] or ""), cell_style),
                Paragraph(str(row["threat"]), cell_style),
                Paragraph(str(row["vulnerability"]), cell_style),
                str(row["risk_score"]),
                str(row["risk_level"])
            ])

        elements.append(
            create_pdf_table(
                risk_data,
                [10 * mm, 30 * mm, 32 * mm, 38 * mm, 15 * mm, 28 * mm]
            )
        )

    # MITIGATION

    elements.append(
        Paragraph("4. Risk Mitigation Activities", heading_style)
    )

    if treatments.empty:

        elements.append(
            Paragraph(
                "No mitigation treatments have been recorded.",
                body_style
            )
        )

    else:

        treatment_data = [[
            "ID",
            "Asset",
            "Recommendation",
            "Status"
        ]]

        for _, row in treatments.iterrows():

            treatment_data.append([
                str(row["treatment_id"]),
                Paragraph(str(row["asset_name"] or ""), cell_style),
                Paragraph(str(row["recommendation"]), cell_style),
                str(row["status"])
            ])

        elements.append(
            create_pdf_table(
                treatment_data,
                [12 * mm, 35 * mm, 83 * mm, 23 * mm]
            )
        )

    # CONCLUSION

    elements.append(
        Paragraph("5. Conclusion", heading_style)
    )

    conclusion = (
        f"The assessment identified {total_risks} cybersecurity "
        f"risks across {total_assets} registered assets. "
        f"Among these, {high} are classified as high risk, "
        f"{medium} as medium risk and {low} as low risk. "
        "The institution should prioritise high-risk issues, "
        "implement suitable security controls, maintain "
        "regular backups and conduct periodic security reviews."
    )

    elements.append(
        Paragraph(conclusion, body_style)
    )

    elements.append(
        Paragraph(
            "<b>Note:</b> This report reflects the records "
            "currently stored in CyberShield. Risk classifications "
            "are based on the project's configured scoring model "
            "and should be reviewed by the institution.",
            body_style
        )
    )

    # FOOTER

    def add_footer(canvas, document):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            18 * mm,
            10 * mm,
            "CyberShield | Cyber Risk Management System"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    doc.build(
        elements,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer.getvalue()


# -----------------------------------------
# 4. REPORT GENERATION PAGE
# -----------------------------------------

def report_generation_page():

    st.title("📄 Cybersecurity Report Generation")

    st.write(
        "Generate a downloadable institutional cybersecurity "
        "risk assessment report using your stored project data."
    )

    st.divider()

    st.subheader("Report Configuration")

    institution_name = st.text_input(
        "Institution Name",
        placeholder="Enter your college or institution name"
    )

    st.info(
        "The report will automatically collect the latest "
        "assets, risks and mitigation treatments from the database."
    )

    if st.button(
        "Generate PDF Report",
        use_container_width=True
    ):

        if not institution_name.strip():

            st.error("Please enter the institution name.")

        else:

            try:

                pdf_data = generate_pdf_report(
                    institution_name.strip()
                )

                st.session_state["generated_pdf"] = pdf_data
                st.success("PDF report generated successfully!")

            except Exception as error:

                st.error(f"Unable to generate report: {error}")

    if "generated_pdf" in st.session_state:

        st.divider()

        st.subheader("Your Report Is Ready")

        st.download_button(
            label="⬇️ Download CyberShield PDF Report",
            data=st.session_state["generated_pdf"],
            file_name="CyberShield_Risk_Assessment_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )
