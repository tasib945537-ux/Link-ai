from io import BytesIO
from fastapi.testclient import TestClient
from backend.app import app
from backend.documents import make_pdf

client = TestClient(app)

def test_local_conversation_storage(tmp_path, monkeypatch):
    import backend.storage as storage
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "test.sqlite3")
    storage.init_db()
    cid=storage.create_conversation("Test")
    storage.add_message(cid,"user","Hello")
    data=storage.get_conversation(cid)
    assert data["messages"][0]["content"] == "Hello"

def test_document_exports_are_created():
    assert make_pdf("Test","Hello").startswith(b"%PDF")
    from backend.documents import make_docx, make_xlsx
    assert make_docx("Test","Hello").startswith(b"PK")
    assert make_xlsx("Test",[["A","B"],["1","2"]]).startswith(b"PK")

def test_document_export_endpoint():
    response=client.post("/api/files/export",json={"format":"pdf","title":"Test","text":"Hello"})
    assert response.status_code == 200
    assert response.content.startswith(b"%PDF")

def test_document_reader_endpoint():
    pdf=make_pdf("Test","Extract this sentence")
    response=client.post("/api/files/read",files={"file":("sample.pdf",pdf,"application/pdf")})
    assert response.status_code == 200
    assert "Extract this sentence" in response.json()["text"]

def test_search_reports_missing_provider_cleanly(monkeypatch):
    import backend.search as search
    monkeypatch.setattr(search.os,"getenv",lambda key,default="": "" if key=="SEARXNG_URL" else default)
    response=client.post("/api/search",json={"query":"example"})
    assert response.status_code == 503
