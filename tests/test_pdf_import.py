import io

import app.api.routes as routes


class _FakePage:
    def __init__(self, text: str):
        self._text = text

    def extract_text(self):
        return self._text


class _FakeReader:
    def __init__(self, _stream):
        self.pages = [_FakePage("Task A\n\nTask B\n")]


def test_import_pdf_creates_tasks(client, monkeypatch):
    monkeypatch.setattr(routes, "PdfReader", _FakeReader)

    pdf_bytes = b"%PDF-1.4 fake"
    files = {"file": ("tasks.pdf", io.BytesIO(pdf_bytes), "application/pdf")}

    r = client.post("/api/tasks/import-pdf", files=files)
    assert r.status_code == 201
    data = r.json()
    assert [t["title"] for t in data] == ["Task A", "Task B"]


def test_import_pdf_invalid_content_type(client):
    files = {"file": ("tasks.txt", io.BytesIO(b"x"), "text/plain")}
    r = client.post("/api/tasks/import-pdf", files=files)
    assert r.status_code == 400
