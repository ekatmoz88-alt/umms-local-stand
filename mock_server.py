"""Local-only SOAP 1.1 mock for the UMMS client stand.

This server returns deliberately minimal SOAP responses. It is not an
implementation of UMMS business logic and must never be exposed publicly.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from xml.etree import ElementTree as ET

HOST = "127.0.0.1"
PORT = 8099
PATH = "/mock"
SOAP_NS = "http://schemas.xmlsoap.org/soap/envelope/"
UMMS_NS = "http://np.ws.umms.fms.gov.ru/"
OPERATIONS = {
    "getAddressDetail",
    "getCountryDictionary",
    "getDocumentDetail",
    "getPersonAddresses",
    "getPersonCasesInfo",
    "getPersonDocuments",
    "issueNewDocument",
    "rollbackIssueNewDocument",
    "searchPersonFile",
}


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def make_response(operation: str) -> bytes:
    envelope = ET.Element(f"{{{SOAP_NS}}}Envelope")
    body = ET.SubElement(envelope, f"{{{SOAP_NS}}}Body")
    response = ET.SubElement(body, f"{{{UMMS_NS}}}{operation}Response")
    ET.SubElement(response, f"{{{UMMS_NS}}}{operation}Result")
    return ET.tostring(envelope, encoding="utf-8", xml_declaration=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "UMMSLocalMock/1.0"

    def send_xml(self, status: int, payload: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "text/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802
        if self.path != "/health":
            self.send_error(404)
            return
        self.send_xml(200, b"<health>ok</health>")

    def do_POST(self) -> None:  # noqa: N802
        if self.path != PATH:
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 2_000_000:
                self.send_error(400, "Invalid Content-Length")
                return
            raw = self.rfile.read(length)
            root = ET.fromstring(raw)
            if root.tag != f"{{{SOAP_NS}}}Envelope":
                self.send_error(400, "Expected SOAP 1.1 Envelope")
                return
            body = root.find(f"{{{SOAP_NS}}}Body")
            if body is None or len(body) != 1:
                self.send_error(400, "Expected one SOAP Body operation")
                return
            operation_element = body[0]
            operation = local_name(operation_element.tag)
            if operation_element.tag != f"{{{UMMS_NS}}}{operation}":
                self.send_error(400, "Unexpected operation namespace")
                return
            if operation not in OPERATIONS:
                self.send_error(404, "Operation is not in the local allowlist")
                return
            self.send_xml(200, make_response(operation))
        except ET.ParseError:
            self.send_error(400, "Malformed XML")
        except (ValueError, OSError):
            self.send_error(400, "Invalid request")

    def log_message(self, fmt: str, *args: object) -> None:
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    print(f"UMMS local mock listening on http://{HOST}:{PORT}{PATH}")
    print("Loopback only. Do not bind this mock to 0.0.0.0.")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
