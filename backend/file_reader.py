"""Bounded text extraction from common document formats."""
from io import BytesIO
from pathlib import Path
from fastapi import HTTPException
from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader

MAX_UPLOAD = 10 * 1024 * 1024

def extract_document(filename: str, raw: bytes) -> dict:
    if len(raw) > MAX_UPLOAD:
        raise HTTPException(413, "File limit is 10 MB.")
    ext = Path(filename).suffix.lower()
    try:
        if ext == ".pdf":
            reader = PdfReader(BytesIO(raw), strict=False)
            if len(reader.pages) > 80:
                raise HTTPException(413, "PDF limit is 80 pages.")
            text = "\n\n".join((page.extract_text() or "") for page in reader.pages)
        elif ext == ".docx":
            doc = Document(BytesIO(raw))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                parts.extend(" | ".join(cell.text for cell in row.cells) for row in table.rows)
            text = "\n".join(parts)
        elif ext == ".xlsx":
            book = load_workbook(BytesIO(raw), read_only=True, data_only=True)
            parts = []
            for sheet in book.worksheets[:10]:
                parts.append(f"[Sheet: {sheet.title}]")
                for row in sheet.iter_rows(max_row=500, max_col=40, values_only=True):
                    parts.append(" | ".join("" if value is None else str(value) for value in row))
            book.close()
            text = "\n".join(parts)
        elif ext in {".txt", ".md", ".csv", ".json"}:
            text = raw.decode("utf-8-sig")
        else:
            raise HTTPException(415, "Supported formats: PDF, DOCX, XLSX, TXT, MD, CSV, JSON.")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(422, "Could not read this document. It may be damaged or password protected.") from exc
    return {"filename":Path(filename).name,"format":ext.lstrip("."),"text":text[:250000],"truncated":len(text)>250000}
