"""The topic list and the resume / job description upload."""

from nexora.handler import uploads


def test_topic_list_has_keys_labels_and_subtopics(client):
    topics = client.get("/api/topics").json()
    assert topics
    assert set(topics[0]) == {"key", "label", "subtopics"}


def test_extract_text_reads_plain_files_and_rejects_empty_ones(client):
    assert client.post("/api/extract-text", files={"file": ("a.txt", b"hello")}).json() == {"text": "hello"}
    assert client.post("/api/extract-text", files={"file": ("a.txt", b"")}).status_code == 400


def test_extract_text_rejects_a_broken_pdf(client):
    response = client.post("/api/extract-text", files={"file": ("a.pdf", b"not a pdf")})
    assert response.status_code == 400
    assert "Could not read PDF" in response.json()["detail"]


def test_extract_text_rejects_a_file_over_the_size_limit(client, monkeypatch):
    monkeypatch.setattr(uploads, "MAX_UPLOAD_BYTES", 3)
    response = client.post("/api/extract-text", files={"file": ("a.txt", b"too long")})
    assert response.status_code == 400
    assert "too large" in response.json()["detail"]
