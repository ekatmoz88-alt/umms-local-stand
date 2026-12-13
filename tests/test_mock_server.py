#!/usr/bin/env python3
"""
UMMS Local SOAP 1.1 Mock Server
Для локального тестирования SOAP-клиентов.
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

# Синтетические записи для локальных тестов. Не использовать реальные ПДн.
MOCK_PERSONS = [
    {
        "person_id": str(uuid.uuid4()), "fio": "Иванов Иван Иванович",
        "birth_date": "1990-01-01", "birth_place": "г. Тестовый",
        "doc_series": "1111", "doc_num": "222222",
        "doc_date": "2020-01-01", "doc_issuer": "000-000"
    },
    {
        "person_id": str(uuid.uuid4()), "fio": "Петров Петр Петрович",
        "birth_date": "1985-05-05", "birth_place": "г. Примерный",
        "doc_series": "3333", "doc_num": "444444",
        "doc_date": "2015-05-05", "doc_issuer": "111-111"
    },
    {
        # Полностью синтетическая запись для демонстрации обновлённого документа.
        # Не содержит ФИО и реквизитов из реальных скриншотов.
        "person_id": "demo-person-003", "fio": "Синтетический Павел Андреевич",
        "birth_date": "1991-04-12", "birth_place": "г. Учебный",
        "doc_series": "8888", "doc_num": "654321",
        "doc_date": "2021-06-15", "doc_issuer": "000-000"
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
            _, local = tag[1:].split("}", 1)
        else:
            local = tag
        return local, None
    except ET.ParseError as e:
        return None, f"XML error: {e}"


def _has_replacement_reason_without_new_persondata(request_body: bytes) -> bool:
    """
    Бизнес-правило processS2: если reason содержит «замен»,
    но newPersonData пуст/отсутствует — это ошибка
    (наблюдалась в UmmsLog.txt, 2014-11-19 15:47:40).
    """
    try:
        root = ET.fromstring(request_body)
    except ET.ParseError:
        return False
    body_el = root.find(f"{{{SOAP_ENV_NS}}}Body")
    if body_el is None or len(body_el) == 0:
        return False
    payload = body_el[0]
    reason = None
    for el in payload.iter():
        local = el.tag.rsplit("}", 1)[-1] if "}" in el.tag else el.tag
        if local in ("reason", "replacementReason"):
            reason = (el.text or "").strip()
            break
    if not reason or "замен" not in reason.lower():
        return False
    has_new = any(
        (el.text or "").strip()
        for el in payload.iter()
        if (el.tag.rsplit("}", 1)[-1] if "}" in el.tag else el.tag) == "newPersonData"
    )
    return not has_new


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

        log.info("SOAP Вызов: %s", op)
        response_xml = ""

        if op == "searchPersonFile":
            items = ""
            for p in MOCK_PERSONS:
                # Экранируем текстовые значения перед вставкой в XML.
                safe_id = escape(p["person_id"])
                safe_fio = escape(p["fio"])
                safe_birth = escape(p["birth_date"])
                safe_place = escape(p["birth_place"])
                safe_series = escape(p["doc_series"])
                safe_num = escape(p["doc_num"])
                safe_date = escape(p["doc_date"])
                items += f"""
                <u:personFile>
                    <u:personId>{safe_id}</u:personId>
                    <u:fio>{safe_fio}</u:fio>
                    <u:birthDate>{safe_birth}</u:birthDate>
                    <u:birthPlace>{safe_place}</u:birthPlace>
                    <u:documentSeriesNumber>{safe_series} {safe_num}</u:documentSeriesNumber>
                    <u:documentIssueDate>{safe_date}</u:documentIssueDate>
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
            safe_id = escape(p["person_id"])
            safe_last_name = escape(p["fio"].split()[0])
            safe_series = escape(p["doc_series"])
            safe_num = escape(p["doc_num"])
            safe_date = escape(p["doc_date"])
            safe_issuer = escape(p["doc_issuer"])
            response_xml = f"""
            <{op}Response xmlns="{NP_NS}" xmlns:u="{UMMS_NP_NS}" xmlns:c="{CORE_NS}">
                <return><out>
                    <u:personId>{safe_id}</u:personId>
                    <u:itemCount>1</u:itemCount>
                    <u:lstPersonDocument>
                        <c:person><c:personId>{safe_id}</c:personId><c:lastName>{safe_last_name}</c:lastName></c:person>
                        <c:document>
                            <c:series>{safe_series}</c:series>
                            <c:number>{safe_num}</c:number>
                            <c:issued>{safe_date}</c:issued>
                            <c:authority>{safe_issuer}</c:authority>
                        </c:document>
                    </u:lstPersonDocument>
                </out></return>
            </{op}Response>
            """

        elif op in ("issueNewDocument", "processS2", "processS3", "processS4"):
            # Бизнес-ошибка processS2: причина замены документа без newPersonData
            if op == "processS2" and _has_replacement_reason_without_new_persondata(body):
                self._send_error(
                    500,
                    "Причина замены документа, предусматривает изменение УД. "
                    "Но новые данные не изменены или не указанны.",
                )
                return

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
        fault = (
            '<soapenv:Fault>'
            '<faultcode>soapenv:Server</faultcode>'
            f'<faultstring>{escape(msg)}</faultstring>'
            '</soapenv:Fault>'
        )
        self._send(status, build_envelope("Fault", fault), "text/xml; charset=utf-8")


def main():
    server = HTTPServer((HOST, PORT), Handler)
    log.info("Mock UMMS запущен на http://%s:%s%s", HOST, PORT, PATH)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Остановка сервера...")


if __name__ == "__main__":
    main()
