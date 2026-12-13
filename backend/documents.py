"""Document export helpers. Inputs are plain text or tabular JSON, never arbitrary file paths."""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import mm
from docx import Document
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from fastapi import HTTPException

def make_pdf(title: str, text: str) -> bytes:
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=18*mm,bottomMargin=18*mm)
    styles=getSampleStyleSheet()
    story=[Paragraph(title[:160],styles["Title"]),Spacer(1,8)]
    for line in text.splitlines()[:12000]:
        story.append(Paragraph(line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;") or " ",styles["BodyText"]))
        story.append(Spacer(1,3))
    doc.build(story)
    return out.getvalue()

def make_docx(title: str, text: str) -> bytes:
    doc=Document()
    doc.add_heading(title[:160],0)
    for line in text.splitlines()[:12000]:
        doc.add_paragraph(line)
    out=BytesIO(); doc.save(out); return out.getvalue()

def make_xlsx(title: str, rows: list[list[str]]) -> bytes:
    if len(rows)>5000 or any(len(r)>50 for r in rows):
        raise HTTPException(413,"Spreadsheet limit is 5,000 rows and 50 columns.")
    wb=Workbook(); ws=wb.active; ws.title="Lumen Data"
    ws.append([title[:100]])
    for row in rows:
        ws.append([str(cell)[:20000] for cell in row])
    for col in ws.columns:
        letter=get_column_letter(col[0].column)
        ws.column_dimensions[letter].width=min(48,max(12,max(len(str(c.value or "")) for c in col)+2))
    out=BytesIO(); wb.save(out); return out.getvalue()
