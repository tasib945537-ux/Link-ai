from backend.storage import init_db, create_conversation, add_message, get_conversation
from backend.documents import make_docx, make_pdf, make_xlsx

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
    assert make_docx("Test","Hello").startswith(b"PK")
    assert make_xlsx("Test",[["A","B"],["1","2"]]).startswith(b"PK")
