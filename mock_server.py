import datetime
import logging
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from lxml import etree

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

DB_PATH = Path("mock_audit.db")

NS = {
    "soap": "http://xmlsoap.org",
    "ws": "http://fms.gov.ru",
    "np": "http://fms.gov.ru",
    "core": "http://fms.gov.ru",
}

ALLOWED_ROLLBACK_S3_FIELDS = [
    "previousPdd",
    "newPdd",
    "issueNewPddCaseInfo",
    "invalidateBasePddCaseInfo",
    "nextCase",
]


def init_db() -> None:
    """Создаёт таблицы User, UserRole и UserAction по схеме локальной БД станции."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS [UserRole] (
                [Code] text primary key,
                [Name] text
            );
            CREATE TABLE IF NOT EXISTS [User] (
                [Login] text primary key,
                [Password] text not null,
                [RoleCode] text not null,
                foreign key ([RoleCode]) references [UserRole] ([Code])
            );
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
            );
            INSERT OR IGNORE INTO [UserRole] ([Code], [Name]) VALUES ('Administrator', 'Administrator');
            INSERT OR IGNORE INTO [User] ([Login], [Password], [RoleCode]) VALUES ('admin', 'admin', 'Administrator');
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
    """Записывает событие вызова SOAP-метода в таблицу UserAction."""
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    with sqlite3.connect(DB_PATH) as conn:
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
                "admin",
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
    res = node.xpath(xpath_expr, namespaces=NS)
    return res[0].strip() if res and res[0] else None


def extract_and_log_rollback_s3(op_node: etree._Element, raw_xml: str) -> None:
    """Валидирует rollbackS3 и сохраняет реквизиты newPdd / previousPdd в UserAction."""
    arg0_nodes = op_node.xpath("./arg0")
    if len(arg0_nodes) != 1:
        raise ValueError("Ожидается ровно один unqualified-элемент <arg0>")

    in_nodes = arg0_nodes[0].xpath("./in")
    if len(in_nodes) != 1:
        raise ValueError("Ожидается ровно один unqualified-элемент <in> внутри <arg0>")

    in_node = in_nodes[0]
    actual_tags = [etree.QName(child).localname for child in in_node]

    unknown = [t for t in actual_tags if t not in ALLOWED_ROLLBACK_S3_FIELDS]
    if unknown:
        raise ValueError(f"Недопустимые элементы в RollbackS3RequestType: {unknown}")

    indices = [ALLOWED_ROLLBACK_S3_FIELDS.index(t) for t in actual_tags]
    if indices != sorted(indices) or len(indices) != len(set(indices)):
        raise ValueError(f"Нарушен порядок или дублируются элементы в <in>: {actual_tags}")

    # Извлекаем реквизиты из newPdd (приоритетно) или previousPdd для аудита
    target_pdd = in_node.xpath("./np:newPdd", namespaces=NS) or in_node.xpath("./np:previousPdd", namespaces=NS)
    doc_series = doc_number = first_name = last_name = middle_name = None
    if target_pdd:
        pdd = target_pdd[0]
        doc_series = _first_text(pdd, "./core:document/core:series/text()")
        doc_number = _first_text(pdd, "./core:document/core:number/text()")
        first_name = _first_text(pdd, "./core:person/core:firstName/text()")
        last_name = _first_text(pdd, "./core:person/core:lastName/text()")
        middle_name = _first_text(pdd, "./core:person/core:middleName/text()")

    task_number = _first_text(in_node, "./np:issueNewPddCaseInfo/core:number/text()")
    task_date = _first_text(in_node, "./np:issueNewPddCaseInfo/core:date/text()")

    log_user_action(
        action="Отмена сценария S3 (rollbackS3)",
        description="Сценарий S3 успешно откачен на мок-стенде",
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
    return build_soap_envelope(
        f"""<soap:Fault>
      <faultcode>{fault_code}</faultcode>
      <faultstring>{fault_string}</faultstring>
    </soap:Fault>"""
    )


class UmmsSoapHandler(BaseHTTPRequestHandler):
    def _send_xml(self, status_code: int, payload: bytes) -> None:
        self.send_response(status_code)
        self.send_header("Content-Type", "text/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        if self.path.endswith("?wsdl"):
            wsdl = f"""<?xml version="1.0" encoding="utf-8"?>
<definitions xmlns="http://xmlsoap.org"
             xmlns:soap="http://xmlsoap.org"
             xmlns:tns="{NS['ws']}"
             targetNamespace="{NS['ws']}"
             name="UmmsNpImplService">
  <service name="UmmsNpImplService">
    <port name="UmmsNpImplPort" binding="tns:UmmsNpImplPortBinding">
      <soap:address location="http://localhost:8080/UmmsNpImplService/UmmsNpImpl"/>
    </port>
  </service>
</definitions>""".encode("utf-8")
            self._send_xml(200, wsdl)
            return
        self._send_xml(404, b"Not Found")

    def do_POST(self) -> None:
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length)
        raw_text = raw_body.decode("utf-8", errors="replace")
        soap_action = self.headers.get("SOAPAction", "")
        logging.info("POST %s | SOAPAction=%s | Bytes=%d", self.path, soap_action, len(raw_body))

        try:
            root = etree.fromstring(raw_body)
            body_nodes = root.xpath("/soap:Envelope/soap:Body/*", namespaces=NS)
            if not body_nodes:
                raise ValueError("Пустой <soap:Body>")

            op_node = body_nodes[0]
            op_qname = etree.QName(op_node)
            if op_qname.namespace != NS["ws"]:
                raise ValueError(f"Неверное пространство имён операции: {op_qname.namespace}")

            op_name = op_qname.localname

            if op_name == "rollbackS3":
                extract_and_log_rollback_s3(op_node, raw_text)
                resp = build_soap_envelope(f'<ns2:rollbackS3Response xmlns:ns2="{NS["ws"]}"/>')
                self._send_xml(200, resp)

            elif op_name == "processS3":
                log_user_action(action="Выполнение сценария S3 (processS3)", description="Запрос processS3", raw_xml=raw_text)
                resp = build_soap_envelope(
                    f"""<ns2:processS3Response xmlns:ns2="{NS['ws']}">
                      <return>
                        <newPdd xmlns="{NS['np']}">
                          <person xmlns="{NS['core']}"><id>1001</id><personId>P-9001</personId></person>
                          <document xmlns="{NS['core']}"><id>2002</id><series>4015</series><number>654321</number></document>
                        </newPdd>
                      </return>
                    </ns2:processS3Response>"""
                )
                self._send_xml(200, resp)

            elif op_name == "searchPersonFile":
                log_user_action(action="Поиск досье (searchPersonFile)", description="Запрос searchPersonFile", raw_xml=raw_text)
                resp = build_soap_envelope(
                    f"""<ns2:searchPersonFileResponse xmlns:ns2="{NS['ws']}">
                      <return>
                        <countItems xmlns="{NS['np']}">1</countItems>
                        <personFile xmlns="{NS['np']}">
                          <personId>P-9001</personId>
