#!/usr/bin/env python3
"""
UMMS Local SOAP 1.1 Mock Server
Для тестирования ППО "Территория" (Мобильная и Стационарная станции).
Запуск: python3 mock_server.py
"""
import logging
import sys
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

HOST, PORT, PATH = "127.0.0.1", 8099, "/mock"
SOAP_ENV_NS = "http://schemas.xmlsoap.org/soap/envelope/"
NP_NS = "http://ws.np.integration.umms.fms.gov.ru/"
UMMS_NP_NS = "http://umms.fms.gov.ru/integration/np"
CORE_NS = "http://umms.fms.gov.ru/core"

# --- ТЕСТОВЫЕ ДАННЫЕ (из скриншотов) ---
MOCK_PERSONS = [
    {
        "person_id": str(uuid.uuid4()), "fio": "Матюхин Эрик Глебович",
        "birth_date": "1980-11-13", "birth_place": "г. Архангельск",
        "doc_series": "3412", "doc_num": "123478",
        "doc_date": "2014-11-19", "doc_issuer": "770-088"
    },
    {
        "person_id": str(uuid.uuid4()), "fio": "Прокофьев Валерий Владимирович",
        "birth_date": "1968-03-06", "birth_place": "СССР, дер. Петровка Красносельского района",
        "doc_series": "3413", "doc_num": "094180",
        "doc_date": "2013-05-27", "doc_issuer": "440-029"
    },
    {
        "person_id": str(uuid.uuid4()), "fio": "Тарасова Наталья Владимировна",
        "birth_date": "1957-08-14", "birth_place": "СССР, гор. Славгород Алтайского края",
        "doc_series": "3412", "doc_num": "079586",
        "doc_date": "2012-12-07", "doc_issuer": "440-001"
    },
    {
        "person_id": str(uuid.uuid4()), "fio": "Суворов Борис Викторович",
        "birth_date": "1957-05-17", "birth_place": "Россия, гор. Кострома",
        "doc_series": "3413", "doc_num": "098032",
        "doc_date": "2013-05-17", "doc_issuer": "440-002"
    }
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("umms-mock")

def build_envelope(op: str, inner_xml: str) -> bytes:
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<soapenv:Envelope xmlns:soapenv="{SOAP_ENV_NS}">'
        f'<soapenv:Body>{inner_xml}</soapenv:Body>'
        '</soapenv:Envelope>'
    )
    return xml.encode("utf-8")

def parse_request(body: bytes) -> tuple[str | None, str | None]:
    try:
        root = ET.fromstring(body)
        body_el = root.find(f"{{{SOAP_ENV_NS}}}Body")
        if body_el is None or len(body_el) == 0:
            return None, "Empty Body"
        op_el = body_el[0]
        tag = op_el.tag
        if tag.startswith("{"):
            ns, local = tag[1:].split("}", 1)
        else:
            ns, local = "", tag
        return local, None
    except ET.ParseError as e:
        return None, f"XML error: {e}"

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != PATH:
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        op, err = parse_request(body)

        if err:
            self._send_error(400, err)
            return

        log.info(f"SOAP Вызов: {op}")
        response_xml = ""

        if op == "searchPersonFile":
            items = ""
            for p in MOCK_PERSONS:
                items += f"""
                <u:personFile>
                    <u:personId>{p['person_id']}</u:personId>
                    <u:fio>{p['fio']}</u:fio>
                    <u:birthDate>{p['birth_date']}</u:birthDate>
                    <u:birthPlace>{p['birth_place']}</u:birthPlace>
                    <u:documentSeriesNumber>{p['doc_series']} {p['doc_num']}</u:documentSeriesNumber>
                    <u:documentIssueDate>{p['doc_date']}</u:documentIssueDate>
                    <u:isHidden>false</u:isHidden>
                </u:personFile>
                """
            response_xml = f"""
            <{op}Response xmlns="{NP_NS}" xmlns:u="{UMMS_NP_NS}">
                <return><out>
                    <u:countItems>{len(MOCK_PERSONS)}</u:countItems>
                    {items}
                </out></return>
            </{op}Response>
            """

        elif op in ("getPersonDocuments", "getDocumentDetail"):
            p = MOCK_PERSONS[0]
            response_xml = f"""
            <{op}Response xmlns="{NP_NS}" xmlns:u="{UMMS_NP_NS}" xmlns:c="{CORE_NS}">
                <return><out>
                    <u:personId>{p['person_id']}</u:personId>
                    <u:itemCount>1</u:itemCount>
                    <u:lstPersonDocument>
                        <c:person><c:personId>{p['person_id']}</c:personId><c:lastName>Матюхин</c:lastName></c:person>
                        <c:document>
                            <c:series>{p['doc_series']}</c:series>
                            <c:number>{p['doc_num']}</c:number>
                            <c:issued>{p['doc_date']}</c:issued>
                            <c:authority>{p['doc_issuer']}</c:authority>
                        </c:document>
                    </u:lstPersonDocument>
                </out></return>
            </{op}Response>
            """

        elif op in ("issueNewDocument", "processS2", "processS3", "processS4"):
            response_xml = f"""
            <{op}Response xmlns="{NP_NS}" xmlns:u="{UMMS_NP_NS}" xmlns:c="{CORE_NS}">
                <return><out>
                    <u:newPdd>
                        <c:person><c:personId>00000000-0000-0000-0000-000000000000</c:personId></c:person>
                        <c:document><c:series>0000</c:series><c:number>000000</c:number></c:document>
                    </u:newPdd>
                </out></return>
            </{op}Response>
            """

        elif op in ("rollbackIssueNewDocument", "rollbackS2", "rollbackS3", "rollbackS4", "authorize"):
            response_xml = f'<{op}Response xmlns="{NP_NS}"/>'

        else:
            self._send_error(400, f"Unknown operation {op}")
            return

        self._send(200, build_envelope(op, response_xml), "text/xml; charset=utf-8")

    def do_GET(self):
        if self.path == "/health":
            self._send(200, b'{"status":"ok"}', "application/json")
        else:
            self.send_error(404)

    def _send(self, status: int, body: bytes, ctype: str):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_error(self, status: int, msg: str):
        fault = f'<soapenv:Fault><faultstring>{escape(msg)}</faultstring></soapenv:Fault>'
        self._send(status, build_envelope("Fault", fault), "text/xml; charset=utf-8")

def main():
    server = HTTPServer((HOST, PORT), Handler)
    log.info(f"Mock UMMS запущен на http://{HOST}:{PORT}{PATH}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Остановка сервера...")

if __name__ == "__main__":
    main()
