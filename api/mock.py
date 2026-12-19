from http.server import BaseHTTPRequestHandler
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

SOAP_ENV = "http://schemas." + "xmlsoap.org/soap/envelope/"
ROLLBACK_ORDER = ["previousPdd", "newPdd", "issueNewPddCaseInfo", "invalidateBasePddCaseInfo", "nextCase"]

def soap_fault(msg: str) -> str:
    return f'<?xml version="1.0" encoding="UTF-8"?><soapenv:Envelope xmlns:soapenv="{SOAP_ENV}"><soapenv:Body><soapenv:Fault><faultcode>soapenv:Client</faultcode><faultstring>{escape(msg)}</faultstring></soapenv:Fault></soapenv:Body></soapenv:Envelope>'

def process_soap(raw_xml: str) -> tuple[int, str]:
    try:
        root = ET.fromstring(raw_xml)
    except ET.ParseError as e:
        return 500, soap_fault(f"XML ParseError: {e}")

    body = root.find(f"{{{SOAP_ENV}}}Body")
    if body is None or not len(body):
        return 500, soap_fault("Missing soapenv:Body or operation element")

    op_el = body[0]
    op = op_el.tag.split("}")[-1]
    if op == "rollbackS3":
        in_el = op_el.find(".//in")
        if in_el is not None:
            tags = [c.tag.split("}")[-1] for c in in_el]
            expected = [t for t in ROLLBACK_ORDER if t in tags]
            if tags != expected:
                return 500, soap_fault(f"Invalid rollbackS3 field order: {tags}")

    fio = escape(root.findtext(".//fio") or "Синтетический Павел Андреевич")
    if op == "searchPersonFile":
        res = f"<countItems>1</countItems><personFile><personId>PERSON-UID-0001</personId><fio>{fio}</fio><lastDocument>8888 654321</lastDocument></personFile>"
    elif op == "getCountryDictionary":
        res = "<element>643</element><value>РОССИЯ (СИНТЕТИЧЕСКИЙ СПРАВОЧНИК)</value>"
    else:
        res = f"<status>OK</status><operation>{escape(op)}</operation><synthetic>true</synthetic>"

    return 200, f'<?xml version="1.0" encoding="UTF-8"?><soapenv:Envelope xmlns:soapenv="{SOAP_ENV}" xmlns:ns2="http://fms.gov.ru"><soapenv:Body><ns2:{escape(op)}Response><return>{res}</return></ns2:{escape(op)}Response></soapenv:Body></soapenv:Envelope>'

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(n).decode("utf-8", errors="replace")
        status, xml = process_soap(raw)
        data = xml.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
