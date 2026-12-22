import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer
from xml.etree import ElementTree as ET

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import mock_server


SOAP_NS = "http://schemas.xmlsoap.org/soap/envelope/"
WS_NS = "urn:example:umms:ws"
NP_NS = "urn:example:umms:integration:np"
CORE_NS = "urn:example:umms:core"

ROLLBACK_S3_REQUEST_XML = """<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
               xmlns:xsi="http://w3.org"
               xmlns:xsd="http://w3.org">
  <soap:Body>
    <rollbackS3 xmlns="urn:example:umms:ws">
      <arg0 xmlns="">
        <in>
          <previousPdd xmlns="urn:example:umms:integration:np">
            <person xmlns="urn:example:umms:core">
              <id>1001</id>
              <personId>P-9001</personId>
              <lastName>СИНТЕТИЧЕСКИЙ</lastName>
              <firstName>ПАВЕЛ</firstName>
              <middleName>АНДРЕЕВИЧ</middleName>
              <birthDate>1985-05-15</birthDate>
            </person>
            <document xmlns="urn:example:umms:core">
              <id>2001</id>
              <type>
                <type>DOCUMENT_TYPE</type>
                <element>1</element>
                <value>Паспорт гражданина РФ</value>
              </type>
              <series>8888</series>
              <number>654321</number>
              <issued>2021-06-15</issued>
            </document>
            <entered xmlns="urn:example:umms:integration:np">true</entered>
          </previousPdd>
          <newPdd xmlns="urn:example:umms:integration:np">
            <person xmlns="urn:example:umms:core">
              <id>1001</id>
              <personId>P-9001</personId>
            </person>
            <document xmlns="urn:example:umms:core">
              <id>2002</id>
              <type>
                <type>DOCUMENT_TYPE</type>
                <element>1</element>
                <value>Паспорт гражданина РФ</value>
              </type>
              <series>8889</series>
              <number>654322</number>
              <issued>2026-12-14</issued>
            </document>
          </newPdd>
          <issueNewPddCaseInfo xmlns="urn:example:umms:integration:np">
            <id xmlns="urn:example:umms:core">3001</id>
            <date xmlns="urn:example:umms:core">2026-12-14T10:00:00</date>
            <number xmlns="urn:example:umms:core">CASE-S3-NEW-01</number>
            <statusDate xmlns="urn:example:umms:core">2026-12-14T10:05:00</statusDate>
          </issueNewPddCaseInfo>
          <invalidateBasePddCaseInfo xmlns="urn:example:umms:integration:np">
            <id xmlns="urn:example:umms:core">3002</id>
            <date xmlns="urn:example:umms:core">2026-12-14T10:00:00</date>
            <number xmlns="urn:example:umms:core">CASE-S3-INV-01</number>
            <statusDate xmlns="urn:example:umms:core">2026-12-14T10:05:00</statusDate>
          </invalidateBasePddCaseInfo>
        </in>
      </arg0>
    </rollbackS3>
  </soap:Body>
</soap:Envelope>
""".encode("utf-8")


class TestRollbackS3Contract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), mock_server.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def _post_soap(self, payload: bytes):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/mock",
            data=payload,
            headers={
                "Content-Type": "text/xml; charset=utf-8",
                "SOAPAction": '""',
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()

    def test_rollback_s3_request_xml_order(self):
        """Проверяет точную вложенность rollbackS3 -> arg0 -> in и порядок полей."""
        root = ET.fromstring(ROLLBACK_S3_REQUEST_XML)
        op_node = root.find(f"{{{SOAP_NS}}}Body/{{{WS_NS}}}rollbackS3")
        self.assertIsNotNone(op_node)

        arg0_node = op_node.find("arg0")
        self.assertIsNotNone(arg0_node)

        in_node = arg0_node.find("in")
        self.assertIsNotNone(in_node)

        actual_tags = [child.tag.split("}")[-1] for child in in_node]
        self.assertEqual(
            actual_tags,
            [
                "previousPdd",
                "newPdd",
                "issueNewPddCaseInfo",
                "invalidateBasePddCaseInfo",
            ],
        )

    def test_rollback_s3_endpoint_returns_void_response(self):
        """Валидный запрос rollbackS3 → HTTP 200 и пустой элемент rollbackS3Response."""
        status, body = self._post_soap(ROLLBACK_S3_REQUEST_XML)
        self.assertEqual(status, 200, f"Ожидался HTTP 200, получено {status}: {body}")

        root = ET.fromstring(body)
        self.assertIsNone(root.find(f".//{{{SOAP_NS}}}Fault"))

        resp_node = root.find(f"{{{SOAP_NS}}}Body/{{{WS_NS}}}rollbackS3Response")
        self.assertIsNotNone(resp_node)
        self.assertEqual(len(list(resp_node)), 0)

    def test_rollback_s3_rejects_wrong_field_order(self):
        """Нарушение порядка элементов в RollbackS3RequestType → HTTP 500 и SOAP Fault."""
        invalid_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">'
            '<soap:Body>'
            '<rollbackS3 xmlns="urn:example:umms:ws">'
            '<arg0 xmlns=""><in>'
            '<newPdd xmlns="urn:example:umms:integration:np"/>'
            '<previousPdd xmlns="urn:example:umms:integration:np"/>'
            '</in></arg0>'
            '</rollbackS3>'
            '</soap:Body>'
            '</soap:Envelope>'
        ).encode("utf-8")

        status, body = self._post_soap(invalid_xml)
        self.assertEqual(status, 500)

        root = ET.fromstring(body)
        self.assertIsNotNone(root.find(f".//{{{SOAP_NS}}}Fault"))


if __name__ == "__main__":
    unittest.main()
