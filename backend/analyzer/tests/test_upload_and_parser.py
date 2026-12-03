import io

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from docx import Document as DocxDocument
from reportlab.pdfgen import canvas
from rest_framework.test import APIClient

User = get_user_model()


def _make_pdf_bytes(text: str) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(72, 720, text)
    c.save()
    return buf.getvalue()


def _make_docx_bytes(text: str) -> bytes:
    buf = io.BytesIO()
    doc = DocxDocument()
    doc.add_paragraph(text)
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture
def auth_client(db):
    user = User.objects.create_user(username="tester", password="secret123", email="t@example.com")
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.mark.django_db
def test_upload_valid_txt_pdf_docx(auth_client):
    # TXT
    txt_file = SimpleUploadedFile("fluxo.txt", b"Etapa 1: Receber pedido.\nEtapa 2: Aprovar.", content_type="text/plain")
    res_txt = auth_client.post(
        "/api/documents/upload/",
        {"title": "Doc TXT", "process_type": "Vendas", "file": txt_file},
        format="multipart",
    )
    assert res_txt.status_code == 201
    assert res_txt.data["source_filename"] == "fluxo.txt"
    assert "Receber pedido" in res_txt.data["raw_text"]

    # PDF
    pdf_bytes = _make_pdf_bytes("Processo de compras corporativas")
    pdf_file = SimpleUploadedFile("compras.pdf", pdf_bytes, content_type="application/pdf")
    res_pdf = auth_client.post(
        "/api/documents/",
        {"title": "Doc PDF", "process_type": "Compras", "file": pdf_file},
        format="multipart",
    )
    assert res_pdf.status_code == 201
    assert res_pdf.data["source_filename"] == "compras.pdf"
    assert "Processo de compras corporativas" in res_pdf.data["raw_text"]

    # DOCX
    docx_bytes = _make_docx_bytes("Fluxo de onboarding de clientes enterprise")
    docx_file = SimpleUploadedFile(
        "onboarding.docx",
        docx_bytes,
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    res_docx = auth_client.post(
        "/api/documents/upload/",
        {"title": "Doc DOCX", "process_type": "CS", "file": docx_file},
        format="multipart",
    )
    assert res_docx.status_code == 201
    assert res_docx.data["source_filename"] == "onboarding.docx"
    assert "onboarding de clientes enterprise" in res_docx.data["raw_text"]


@pytest.mark.django_db
def test_upload_invalid_files(auth_client):
    # Extensão não permitida
    exe_file = SimpleUploadedFile("virus.exe", b"MZ...", content_type="application/octet-stream")
    res_ext = auth_client.post(
        "/api/documents/upload/",
        {"title": "Invalid Ext", "file": exe_file},
        format="multipart",
    )
    assert res_ext.status_code == 400

    # Arquivo vazio -> 422
    empty_txt = SimpleUploadedFile("vazio.txt", b"", content_type="text/plain")
    res_empty = auth_client.post(
        "/api/documents/upload/",
        {"title": "Empty", "file": empty_txt},
        format="multipart",
    )
    assert res_empty.status_code == 422

    # PDF corrompido -> 422
    bad_pdf = SimpleUploadedFile("corrompido.pdf", b"not-a-real-pdf", content_type="application/pdf")
    res_bad_pdf = auth_client.post(
        "/api/documents/upload/",
        {"title": "Bad PDF", "file": bad_pdf},
        format="multipart",
    )
    assert res_bad_pdf.status_code == 422

    # Tamanho > 5MB -> 400
    huge_txt = SimpleUploadedFile("grande.txt", b"a" * (5 * 1024 * 1024 + 10), content_type="text/plain")
    res_huge = auth_client.post(
        "/api/documents/upload/",
        {"title": "Huge", "file": huge_txt},
        format="multipart",
    )
    assert res_huge.status_code == 400
