#!/usr/bin/env python3
"""Локальный SOAP mock для проверки выбранных структур запросов и ответов.

Стенд не является реализацией сервера UMMS и не подтверждает совместимость
с production endpoint. Слушает только loopback: 127.0.0.1.
"""
import datetime
import logging
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from lxml import etree

PATH = "/mock"

# SOAP 1.1 envelope namespace.
# Namespace urn:example:umms:* — синтетические значения публичного mock-контракта.
# Они намеренно отличаются от namespace, извлечённых из исходного C# proxy.
NS = {
    "soap": "http://schemas.xmlsoap.org/soap/envelope/",
    "ws": "urn:example:umms:ws",
    "np": "urn:example:umms:integration:np",
    "core": "urn:example:umms:core",
}

ALLOWED_ROLLBACK_S3_FIELDS = [
    "previousPdd",
    "newPdd",
    "issueNewPddCaseInfo",
    "invalidateBasePddCaseInfo",
    "nextCase",
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("umms-local-mock")


def runtime_config(environ=None) -> tuple[str, int, Path]:
    """Read validated bind and audit-database settings from the environment."""
    env = os.environ if environ is None else environ
    host = env.get("UMMS_MOCK_HOST", "127.0.0.1").strip()
    if not host:
        raise ValueError("UMMS_MOCK_HOST must not be empty")
    try:
        port = int(env.get("UMMS_MOCK_PORT", "8099"))
    except ValueError as exc:
        raise ValueError("UMMS_MOCK_PORT must be an integer") from exc
    if not 1 <= port <= 65535:
        raise ValueError("UMMS_MOCK_PORT must be between 1 and 65535")
    db_path = Path(env.get("UMMS_MOCK_DB_PATH", "mock_audit.db")).expanduser()
    return host, port, db_path


def init_db() -> None:
    """Создаёт только таблицу аудита mock-запросов; авторизация здесь не реализована."""
    db_path = runtime_config()[2]
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS [UserAction] (
                [Id] integer primary key autoincrement,
                [Login] text not null,
                [Timestamp] datetime not null,
                [Action] text not null,
                [Description] text null,
                [TaskNumber] text null,
                [TaskDate] datetime null,
                [DocSeries] text null,
                [DocNumber] text null,
                [DocFirstName] text null,
                [DocLastName] text null,
                [DocMiddleName] text null,
                [PrintXml] text null,
                [CustomData] text null
            )
            """
        )


def log_user_action(
    action: str,
    description: str,
    raw_xml: str,
    task_number: str | None = None,
    task_date: str | None = None,
    doc_series: str | None = None,
    doc_number: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    middle_name: str | None = None,
    custom_data: str | None = None,
) -> None:
    """Записывает событие mock-сервера с синтетическим именем субъекта."""
    init_db()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    with sqlite3.connect(runtime_config()[2]) as conn:
        conn.execute(
            """
            INSERT INTO [UserAction] (
                [Login], [Timestamp], [Action], [Description],
                [TaskNumber], [TaskDate], [DocSeries], [DocNumber],
                [DocFirstName], [DocLastName], [DocMiddleName],
                [PrintXml], [CustomData]
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "mock-user",
                now,
                action,
                description,
                task_number,
                task_date,
                doc_series,
                doc_number,
                first_name,
                last_name,
                middle_name,
                raw_xml,
                custom_data,
            ),
        )


def _first_text(node: etree._Element, xpath_expr: str) -> str | None:
    values = node.xpath(xpath_expr, namespaces=NS)
    return values[0].strip() if values and values[0] else None


def extract_and_log_rollback_s3(op_node: etree._Element, raw_xml: str) -> None:
    """Проверяет порядок полей тестового rollbackS3 payload и пишет аудит."""
    arg0_nodes = op_node.xpath("./arg0")
    if len(arg0_nodes) != 1:
        raise ValueError("Ожидается ровно один unqualified-элемент <arg0>")

    in_nodes = arg0_nodes[0].xpath("./in")
    if len(in_nodes) != 1:
        raise ValueError("Ожидается ровно один unqualified-элемент <in> внутри <arg0>")

    in_node = in_nodes[0]
    children = list(in_node)
    actual_tags = [etree.QName(child).localname for child in children]

    if any(etree.QName(child).namespace != NS["np"] for child in children):
        raise ValueError("Поля rollbackS3 должны использовать namespace mock-контракта")

    unknown = [name for name in actual_tags if name not in ALLOWED_ROLLBACK_S3_FIELDS]
    if unknown:
        raise ValueError(f"Недопустимые элементы в RollbackS3RequestType: {unknown}")

    indices = [ALLOWED_ROLLBACK_S3_FIELDS.index(name) for name in actual_tags]
    if indices != sorted(indices) or len(indices) != len(set(indices)):
        raise ValueError(f"Нарушен порядок или дублируются элементы в <in>: {actual_tags}")

    target_nodes = in_node.xpath("./np:newPdd", namespaces=NS)
    if not target_nodes:
        target_nodes = in_node.xpath("./np:previousPdd", namespaces=NS)

    doc_series = doc_number = first_name = last_name = middle_name = None
    if target_nodes:
        pdd = target_nodes[0]
        doc_series = _first_text(pdd, "./core:document/core:series/text()")
        doc_number = _first_text(pdd, "./core:document/core:number/text()")
        first_name = _first_text(pdd, "./core:person/core:firstName/text()")
        last_name = _first_text(pdd, "./core:person/core:lastName/text()")
        middle_name = _first_text(pdd, "./core:person/core:middleName/text()")

    task_number = _first_text(in_node, "./np:issueNewPddCaseInfo/core:number/text()")
    task_date = _first_text(in_node, "./np:issueNewPddCaseInfo/core:date/text()")

    log_user_action(
        action="Отмена сценария S3 (rollbackS3)",
        description="Тестовый запрос rollbackS3 принят локальным mock",
        raw_xml=raw_xml,
        task_number=task_number,
        task_date=task_date,
        doc_series=doc_series,
        doc_number=doc_number,
        first_name=first_name,
        last_name=last_name,
        middle_name=middle_name,
        custom_data=f"fields={','.join(actual_tags)}",
    )


def build_soap_envelope(body_inner_xml: str) -> bytes:
    xml = f"""<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="{NS['soap']}">
  <soap:Body>
    {body_inner_xml}
  </soap:Body>
</soap:Envelope>"""
    return xml.encode("utf-8")


def build_soap_fault(fault_code: str, fault_string: str) -> bytes:
    envelope = etree.Element(etree.QName(NS["soap"], "Envelope"), nsmap={"soap": NS["soap"]})
    body = etree.SubElement(envelope, etree.QName(NS["soap"], "Body"))
    fault = etree.SubElement(body, etree.QName(NS["soap"], "Fault"))
    etree.SubElement(fault, "faultcode").text = fault_code
    etree.SubElement(fault, "faultstring").text = fault_string
    return etree.tostring(envelope, xml_declaration=True, encoding="utf-8")


def build_search_person_file_response() -> bytes:
    """Возвращает синтетический ответ по локальной XSD mock-стенда."""
    response = f"""<ns2:searchPersonFileResponse xmlns:ns2="{NS['ws']}">
      <return>
        <out>
          <countItems xmlns="{NS['np']}">1</countItems>
          <personFile xmlns="{NS['np']}">
            <personId>MOCK-PERSON-001</personId>
            <fio>ТЕСТОВЫЙ ПРИМЕР</fio>
            <birthDate>1990-01-01</birthDate>
            <birthPlace>ТЕСТОВЫЙ ГОРОД</birthPlace>
            <documentSeriesNumber>0000 000000</documentSeriesNumber>
            <documentIssueDate>2020-01-01</documentIssueDate>
            <isHidden>false</isHidden>
          </personFile>
        </out>
      </return>
    </ns2:searchPersonFileResponse>"""
    return build_soap_envelope(response)


class UmmsSoapHandler(BaseHTTPRequestHandler):
    server_version = "UMMSLocalMock/1.1"

    def _send_cors_headers(self) -> None:
        origin = self.headers.get("Origin", "")
        allowed = {
            "https://ekatmoz88-alt.github.io",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        }
        if origin in allowed:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, SOAPAction")

    def do_OPTIONS(self) -> None:
        if self.path != PATH:
            self.send_error(404, "Not Found")
            return
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def _send_xml(self, status_code: int, payload: bytes) -> None:
        self.send_response(status_code)
        self._send_cors_headers()
        self.send_header("Content-Type", "text/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_xml(200, b"<health>ok</health>")
            return
        self.send_error(404, "Not Found")

    def do_POST(self) -> None:
        if self.path != PATH:
            self.send_error(404, "Not Found")
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0 or content_length > 2_000_000:
                raise ValueError("Недопустимый Content-Length")

            raw_body = self.rfile.read(content_length)
            raw_text = raw_body.decode("utf-8", errors="replace")
            root = etree.fromstring(raw_body)

            body_nodes = root.xpath("/soap:Envelope/soap:Body/*", namespaces=NS)
            if len(body_nodes) != 1:
                raise ValueError("Ожидается ровно одна SOAP-операция в Body")

            op_node = body_nodes[0]
            op_qname = etree.QName(op_node)
            if op_qname.namespace != NS["ws"]:
                raise ValueError(f"Неверное пространство имён mock-операции: {op_qname.namespace}")

            op_name = op_qname.localname
            logging.info("SOAP mock operation: %s", op_name)

            if op_name == "rollbackS3":
                extract_and_log_rollback_s3(op_node, raw_text)
                response = build_soap_envelope(
                    f'<ns2:rollbackS3Response xmlns:ns2="{NS["ws"]}"/>'
                )
                self._send_xml(200, response)
                return

            if op_name == "processS3":
                log_user_action(
                    action="Выполнение сценария S3 (processS3)",
                    description="Тестовый запрос processS3",
                    raw_xml=raw_text,
                )
                response = build_soap_envelope(
                    f"""<ns2:processS3Response xmlns:ns2="{NS['ws']}">
                      <return>
                        <newPdd xmlns="{NS['np']}">
                          <person xmlns="{NS['core']}">
                            <id>1001</id><personId>MOCK-PERSON-001</personId>
                          </person>
                          <document xmlns="{NS['core']}">
                            <id>2002</id><series>0000</series><number>000000</number>
                          </document>
                        </newPdd>
                      </return>
                    </ns2:processS3Response>"""
                )
                self._send_xml(200, response)
                return

            if op_name == "searchPersonFile":
                log_user_action(
                    action="Поиск досье (searchPersonFile)",
                    description="Тестовый запрос searchPersonFile",
                    raw_xml=raw_text,
                )
                self._send_xml(200, build_search_person_file_response())
                return

            raise ValueError(f"Операция не реализована в mock: {op_name}")

        except (etree.XMLSyntaxError, ValueError, OSError) as exc:
            fault = build_soap_fault("soap:Server", str(exc))
            self._send_xml(500, fault)

    def log_message(self, fmt: str, *args: object) -> None:
        logging.info("%s - %s", self.address_string(), fmt % args)


# Alias retained for existing tests and callers.
Handler = UmmsSoapHandler


def main() -> None:
    host, port, _ = runtime_config()
    init_db()
    server = ThreadingHTTPServer((host, port), Handler)
    log.info("UMMS local mock listening on http://%s:%s%s", host, port, PATH)
    log.info("Local test mock only; this is not a production UMMS endpoint.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Stopping mock server")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
