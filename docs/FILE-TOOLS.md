# File tools

## Document import
`POST /api/files/read` accepts one file and extracts bounded text from PDF, DOCX, XLSX, TXT, Markdown, CSV, and JSON. Uploads are limited to 10 MB; PDF to 80 pages; spreadsheet extraction to 10 sheets, 500 rows, and 40 columns per sheet.

This is text extraction, not full OCR. Scanned PDFs need an OCR provider, which is not included yet.

## Document export
`POST /api/files/export` creates PDF, DOCX, XLSX, or ZIP downloads from supplied text, rows, or text-file mappings.

## Privacy
The API processes uploads in memory and does not currently provide multi-user file storage. Do not upload sensitive documents to a public deployment until authentication, per-user isolation, retention controls, and storage policies are implemented.
