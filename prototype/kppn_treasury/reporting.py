from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Any
from xml.sax.saxutils import escape

import pandas as pd

from .services import summarize_apbn


def _clean_sheet_name(value: str) -> str:
    return value[:31].replace("/", "-").replace("\\", "-")


def build_report_workbook(title: str, classification: str, period_scope: list[str], region_scope: list[str],
                          frames: dict[str, pd.DataFrame], metadata: pd.DataFrame,
                          summaries: dict[str, Any]) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        info = pd.DataFrame([
            ("Nama laporan", title), ("Instansi", "KPPN Lubuk Linggau"),
            ("Dibuat pada", datetime.now().astimezone().strftime("%d-%m-%Y %H:%M:%S %Z")),
            ("Klasifikasi", classification), ("Periode", ", ".join(period_scope) or "Semua periode"),
            ("Wilayah", ", ".join(region_scope) or "Semua wilayah"),
            ("Catatan", "Nilai dan klasifikasi mengikuti sumber data. Data SIMULATED bukan data resmi."),
        ], columns=["Informasi", "Keterangan"])
        info.to_excel(writer, sheet_name="Ringkasan", index=False)
        for key, frame in frames.items():
            if frame is not None and not frame.empty:
                frame.to_excel(writer, sheet_name=_clean_sheet_name(key), index=False)
        if metadata is not None and not metadata.empty:
            metadata.to_excel(writer, sheet_name="Metadata Sumber", index=False)
        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for column_cells in ws.columns:
                width = min(max(max(len(str(cell.value or "")) for cell in column_cells) + 2, 12), 48)
                ws.column_dimensions[column_cells[0].column_letter].width = width
    return output.getvalue()


def build_report_pdf(title: str, classification: str, period_scope: list[str], region_scope: list[str],
                     frames: dict[str, pd.DataFrame], metadata: pd.DataFrame,
                     summaries: dict[str, Any]) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    output = BytesIO()
    navy = colors.HexColor("#043989")
    cyan = colors.HexColor("#00B5E2")
    gold = colors.HexColor("#FAB715")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="KTIHeading", parent=styles["Heading1"], textColor=navy, spaceAfter=5))
    styles.add(ParagraphStyle(name="KTISub", parent=styles["BodyText"], textColor=colors.HexColor("#526174"), leading=14))
    styles.add(ParagraphStyle(name="KTISmall", parent=styles["BodyText"], fontSize=7, leading=9, alignment=TA_LEFT))
    doc = SimpleDocTemplate(output, pagesize=landscape(A4), rightMargin=14*mm, leftMargin=14*mm, topMargin=15*mm, bottomMargin=15*mm)
    story = [Paragraph("KPPN LUBUK LINGGAU · TREASURY INTELLIGENCE", styles["KTIHeading"]),
             Paragraph(escape(title), styles["Title"]),
             Paragraph(f"Klasifikasi: <b>{escape(classification)}</b> · Periode: {escape(', '.join(period_scope) if period_scope else 'Semua periode')}", styles["KTISub"]),
             Paragraph(f"Wilayah: {escape(', '.join(region_scope) if region_scope else 'Semua wilayah')}", styles["KTISub"]),
             Paragraph(f"Dibuat: {datetime.now().astimezone().strftime('%d-%m-%Y %H:%M:%S %Z')}", styles["KTISub"]), Spacer(1, 8)]
    if classification != "PUBLIC":
        story.append(Paragraph(f"<b>PERHATIAN — {escape(classification)}:</b> Dokumen ini mengandung data yang tidak memenuhi kriteria publikasi. Tidak untuk dipublikasikan sebagai laporan resmi.", styles["BodyText"]))
        story.append(Spacer(1, 8))
    for label, frame in frames.items():
        if frame is None or frame.empty:
            continue
        story.append(Paragraph(label, styles["Heading2"]))
        view = frame.head(35).copy().fillna("-")
        cols = list(view.columns)
        data = [[Paragraph(escape(str(c)), styles["KTISmall"]) for c in cols]]
        for row in view.itertuples(index=False, name=None):
            data.append([Paragraph(escape(str(v)[:90]), styles["KTISmall"]) for v in row])
        available = landscape(A4)[0] - 28*mm
        widths = [available / max(1, len(cols))] * len(cols)
        table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), navy), ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), .25, colors.HexColor("#D8E0EA")),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F2F7FB")]),
            ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 4),
            ("RIGHTPADDING", (0,0), (-1,-1), 4), ("TOPPADDING", (0,0), (-1,-1), 4),
            ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ]))
        story.extend([table, Spacer(1, 9)])
        if len(frame) > 35:
            story.append(Paragraph(f"Pratinjau PDF menampilkan 35 dari {len(frame):,} baris. Gunakan file Excel untuk seluruh baris.", styles["KTISmall"]))
    if metadata is not None and not metadata.empty:
        story.append(Paragraph("Sumber dan metadata", styles["Heading2"]))
        md = metadata[[c for c in ["dataset_name", "data_classification", "data_source", "reporting_period", "validation_status", "publication_status"] if c in metadata.columns]].head(20)
        data = [[Paragraph(escape(str(c)), styles["KTISmall"]) for c in md.columns]]
        data += [[Paragraph(escape(str(v)[:110]), styles["KTISmall"]) for v in row] for row in md.fillna("-").itertuples(index=False, name=None)]
        table = Table(data, repeatRows=1)
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),navy),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.25,colors.grey),("FONTSIZE",(0,0),(-1,-1),7)]))
        story.append(table)
    story += [Spacer(1, 10), Paragraph("Catatan metodologi: ringkasan dan agregasi dihitung dari baris yang lolos filter. Nilai IKPA Nilai Akhir mengikuti workbook sumber; rata-rata indikator merupakan statistik deskriptif dan bukan pembobotan resmi. Data SIMULATED bersifat ilustratif.", styles["KTISmall"])]
    doc.build(story)
    return output.getvalue()
