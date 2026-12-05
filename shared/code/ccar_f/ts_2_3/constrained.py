"""A generic fetch_url and a constrained load_document. Both are MOCKS: nothing is fetched, no network."""
from __future__ import annotations

from urllib.parse import urlsplit

APPROVED_HOSTS = ("docs.example.com", "reports.example.org")   # synthetic hosts
DOCUMENT_EXTENSIONS = (".pdf", ".docx", ".txt", ".md")


def fetch_url(url: str) -> dict:
    """The generic tool: whatever URL arrives is accepted. Nothing in the tool can say no."""
    return {"isError": False, "content": f"(mock) fetched {url}"}


def _reject(description: str, hint: str) -> dict:
    return {"isError": True, "errorCategory": "validation", "isRetryable": False, "description": description, "hint": hint}


def load_document(url: str) -> dict:
    """The constrained alternative: the schema says 'a document URL', and the code enforces it."""
    parts = urlsplit(url)
    if parts.scheme != "https":
        return _reject(f"scheme {parts.scheme or '(none)'!r} is not accepted; documents are loaded over https",
                       "use an https URL of an approved host")
    if parts.username or parts.password:
        return _reject("URLs with embedded credentials are not accepted", "remove the credentials from the URL")
    if parts.port not in (None, 443):
        return _reject(f"port {parts.port} is not accepted", "use the default https port")
    if parts.hostname not in APPROVED_HOSTS:
        return _reject(f"host {parts.hostname!r} is not an approved document host",
                       "ask the coordinator for a document from an approved host")
    path = parts.path.lower()
    if ".." in path.split("/"):
        return _reject(f"path {parts.path!r} contains '..' (path traversal)", "use the document's direct path on the approved host")
    if not path.endswith(DOCUMENT_EXTENSIONS):
        return _reject(f"path {parts.path!r} is not a document file ({', '.join(DOCUMENT_EXTENSIONS)})",
                       "this tool loads document files; for a web page use the search role through the coordinator")
    return {"isError": False, "content": f"(mock) loaded document {parts.path.rsplit('/', 1)[-1]} from {parts.hostname}"}
