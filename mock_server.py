#!/usr/bin/env python3
"""
UMMS Local SOAP 1.1 Mock Server

Wire-контракт восстановлен из UmmsNp.cs:
  * POST /mock, SOAP 1.1 (SOAPAction пустой)
  * Request/Response namespace: http://np.ws.umms.fms.gov.ru/
  * Wrapped Document style; return и out — unqualified (пустой namespace)
  * Бизнес-типы: http://umms.fms.gov.ru/umms-np  и  http://umms.fms.gov.ru/core

Запуск:
    python mock_server.py
"""
from __future__ import annotations

import logging
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

HOST, PORT, PATH = "127.0.0.1", 8099, "/mock"

SOAP_ENV_NS = "http://schemas.xmlsoap.org/soap/envelope/"
NP_NS       = "http://np.ws.umms.fms.gov.ru/"
UMMS_NP_NS  = "http://umms.fms.gov.ru/umms-np"
CORE_NS     = "http://umms.fms.gov.ru/core"

# Backward-compat aliases (используются в tests/test_mock_server.py)
SOAP_NS = SOAP_ENV_NS
UMMS_NS = NP_NS

OPERATIONS = (
    "getPersonAddresses", "getPersonDocuments", "getCountryDictionary",
    "getDocumentDetail", "getAddressDetail", "getPersonCasesInfo",
    "issueNewDocument", "rollbackIssueNewDocument", "searchPersonFile",
)

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("umms-mock")

TEMPLATES = {
    "getPersonAddresses": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out>'
        '<u:personId></u:personId>'
        '<u:itemCount>0</u:itemCount>'
        '</out></return></{op}Response>'
    ),
    "getPersonDocuments": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out>'
        '<u:personId></u:personId>'
        '<u:itemCount>0</u:itemCount>'
        '</out></return></{op}Response>'
    ),
    "getCountryDictionary": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}" xmlns:c="{c}">'
        '<return><out>'
        '<u:country>'
        '<c:type></c:type><c:element></c:element><c:value></c:value>'
        '</u:country>'
        '</out></return></{op}Response>'
    ),
    "getDocumentDetail": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out>'
        '<u:documentId></u:documentId>'
        '<u:militaryStatus>false</u:militaryStatus>'
        '</out></return></{op}Response>'
    ),
    "getAddressDetail": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out>'
        '<u:addressId></u:addressId>'
        '</out></return></{op}Response>'
    ),
    "getPersonCasesInfo": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out>'
        '<u:personId></u:personId>'
        '</out></return></{op}Response>'
    ),
    "issueNewDocument": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out></out></return></{op}Response>'
    ),
    "rollbackIssueNewDocument": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out></out></return></{op}Response>'
    ),
    "searchPersonFile": (
        '<{op}Response xmlns="{np}" xmlns:u="{u}">'
        '<return><out>'
        '<u:countItems>0</u:countItems>'
        '</out></return></{op}Response>'
    ),
}


def build_envelope(operation: str) -> bytes:
    body = TEMPLATES[operation].format(
        op=operation, np=NP_NS, u=UMMS_NP_NS, c=CORE_NS,
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<soapenv:Envelope xmlns:soapenv="{SOAP_ENV_NS}">'
        f'<soapenv:Body>{body}</soapenv:Body>'
        '</soapenv:Envelope>'
    )
    return xml.encode("utf-8")


def build_fault(code: str, message: str) -> bytes:
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<soapenv:Envelope xmlns:soapenv="{SOAP_ENV_NS}">'
        '<soapenv:Body><soapenv:Fault>'
        f'<faultcode>soapenv:{code}</faultcode>'
        f'<faultstring>{escape(message)}</faultstring>'
        '</soapenv:Fault></soapenv:Body></soapenv:Envelope>'
    )
    return xml.encode("utf-8")


def parse_request(body: bytes) -> tuple[str | None, str | None, int]:
    """Возвращает (operation, error, http_status)."""
    try:
        root = ET.fromstring(body)
    except ET.ParseError as e:
        return None, f"XML parse error: {e}", 400

    if root.tag != f"{{{SOAP_ENV_NS}}}Envelope":
        return None, f"Expected SOAP 1.1 Envelope, got {root.tag!r}", 400

    body_el = root.find(f"{{{SOAP_ENV_NS}}}Body")
    if body_el is None:
        return None, "Missing SOAP Body", 400
    if len(body_el) == 0:
        return None, "Empty SOAP Body", 400

    op_el = body_el[0]
    tag = op_el.tag
    if tag.startswith("{"):
        ns, local = tag[1:].split("}", 1)
    else:
        ns, local = "", tag

    if ns != NP_NS:
        return None, f"Wrong operation namespace: {ns!r} (expected {NP_NS!r})", 400
    if local not in OPERATIONS:
        return None, f"Unknown operation: {local!r}", 404

    return local, None, 200


class Handler(BaseHTTPRequestHandler):
    server_version = "UMMS-Mock/1.0"
    protocol_version = "HTTP/1.1"

    def do_POST(self) -> None:
        if self.path.split("?", 1)[0] != PATH:
            self._send(404, b"Not Found", "text/plain")
            return

        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length else b""
        soap_action = self.headers.get("SOAPAction", "")
        log.info("POST path=%r soapaction=%r bytes=%d",
                 self.path, soap_action, len(body))

        operation, error, status = parse_request(body)
        if error:
            log.warning("REJECT %d %s", status, error)
            self._send(status, build_fault("Client", error),
                       "text/xml; charset=utf-8")
            return

        log.info("OK op=%s", operation)
        self._send(200, build_envelope(operation), "text/xml; charset=utf-8")

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/health":
            self._send(200, b'{"status":"ok"}\n', "application/json")
            return
        if path == "/":
            lines = ["UMMS local SOAP mock",
                     f"POST http://{HOST}:{PORT}{PATH}",
                     f"GET  http://{HOST}:{PORT}/health",
                     "", "Operations:"]
            lines += [f"  - {op}" for op in OPERATIONS]
            self._send(200, ("\n".join(lines) + "\n").encode(),
                       "text/plain; charset=utf-8")
            return
        self._send(404, b"Not Found", "text/plain")

    def _send(self, status: int, body: bytes, ctype: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def log_message(self, fmt, *args):  # noqa: A003
        pass


def main() -> int:
    server = HTTPServer((HOST, PORT), Handler)
    log.info("Listening on http://%s:%d%s", HOST, PORT, PATH)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Shutting down")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
