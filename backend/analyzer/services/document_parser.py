import io
import os
import re
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

ALLOWED_MIME_TYPES = {
    ".pdf": {"application/pdf", "application/x-pdf", "application/octet-stream"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/zip",
        "application/octet-stream",
    },
    ".txt": {"text/plain", "text/markdown", "application/octet-stream"},
}


class DocumentParseError(Exception):
    """Erro de validação ou extração de conteúdo de arquivo enviado."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _clean_extracted_text(raw_text: str) -> str:
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_txt(payload: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return payload.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise DocumentParseError(
        "Não foi possível decodificar o arquivo TXT.",
        status_code=422,
    )


def _extract_pdf(payload: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(payload))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    except Exception as exc:
        raise DocumentParseError(
            "Arquivo PDF corrompido ou ilegível.",
            status_code=422,
        ) from exc


def _extract_docx(payload: bytes) -> str:
    try:
        document = DocxDocument(io.BytesIO(payload))
        parts: list[str] = []
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                parts.append(paragraph.text)
        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        return "\n".join(parts)
    except Exception as exc:
        raise DocumentParseError(
            "Arquivo DOCX corrompido ou inválido.",
            status_code=422,
        ) from exc


def extract_text_from_uploaded_file(uploaded_file) -> tuple[str, str]:
    """Valida e extrai texto limpo de arquivos .pdf, .docx ou .txt."""
    if uploaded_file is None:
        raise DocumentParseError("Nenhum arquivo foi enviado.", status_code=400)

    filename = os.path.basename(getattr(uploaded_file, "name", "") or "").strip()
    if not filename:
        raise DocumentParseError("Nome do arquivo inválido.", status_code=400)

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise DocumentParseError(
            "Formato não suportado. Envie apenas arquivos .pdf, .docx ou .txt.",
            status_code=400,
        )

    size = getattr(uploaded_file, "size", None)
    if size is not None and size > MAX_FILE_SIZE_BYTES:
        raise DocumentParseError(
            "Arquivo excede o limite máximo de 5 MB.",
            status_code=400,
        )

    content_type = (getattr(uploaded_file, "content_type", "") or "").split(";")[0].strip().lower()
    if content_type and content_type not in ALLOWED_MIME_TYPES[ext]:
        raise DocumentParseError(
            f"MIME type '{content_type}' incompatível com a extensão '{ext}'.",
            status_code=400,
        )

    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    payload = uploaded_file.read()

    if len(payload) > MAX_FILE_SIZE_BYTES:
        raise DocumentParseError(
            "Arquivo excede o limite máximo de 5 MB.",
            status_code=400,
        )
    if not payload:
        raise DocumentParseError("O arquivo enviado está vazio.", status_code=422)

    if ext == ".txt":
        raw_text = _extract_txt(payload)
    elif ext == ".pdf":
        raw_text = _extract_pdf(payload)
    else:
        raw_text = _extract_docx(payload)

    cleaned = _clean_extracted_text(raw_text)
    if not cleaned:
        raise DocumentParseError(
            "Nenhum texto legível foi encontrado no arquivo enviado.",
            status_code=422,
        )

    return cleaned, filename
