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
DATA_NS = "http://umms.fms.gov.ru/integration/np"
NP_NS = "http://ws.np.integration.umms.fms.gov.ru/"
SEARCH_REQUEST = (
    '<?xml version="1.0"?>'
    '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">'
    '<soap:Body><searchPersonFile '
    'xmlns="http://ws.np.integration.umms.fms.gov.ru/"/>'
    '</soap:Body></soap:Envelope>'
).encode("utf-8")


class TestMockServer(unittest.TestCase):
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

    def post_soap(self, body=SEARCH_REQUEST):
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/mock",
            data=body,
            headers={"Content-Type": "text/xml; charset=utf-8"},
        )
        with urllib.request.urlopen(request) as response:
            return response.status, response.read()

    def test_search_person_file_returns_synthetic_records(self):
        status, response_body = self.post_soap()
        root = ET.fromstring(response_body)

        self.assertEqual(status, 200)
        names = [
            node.text
            for node in root.findall(f".//{{{DATA_NS}}}fio")
        ]
        self.assertEqual(names, ["Иванов Иван Иванович", "Петров Петр Петрович", "Синтетический Павел Андреевич"])
        count = root.find(f".//{{{DATA_NS}}}countItems")
        self.assertEqual(count.text, "3")


    def test_search_person_file_includes_synthetic_updated_document_fixture(self):
        status, response_body = self.post_soap()
        root = ET.fromstring(response_body)
        persons = root.findall(f".//{{{DATA_NS}}}personFile")

        demo_person = next(
            item for item in persons
            if item.findtext(f"{{{DATA_NS}}}fio") == "Синтетический Павел Андреевич"
        )
        self.assertEqual(status, 200)
        self.assertEqual(
            demo_person.findtext(f"{{{DATA_NS}}}documentSeriesNumber"),
            "8888 654321",
        )
        self.assertEqual(
            demo_person.findtext(f"{{{DATA_NS}}}documentIssueDate"),
            "2021-06-15",
        )

    def test_search_person_file_escapes_xml_text(self):
        original_persons = mock_server.MOCK_PERSONS
        mock_server.MOCK_PERSONS = [{
            "person_id": "test-id",
            "fio": 'Тест <admin> & "QA"',
            "birth_date": "1990-01-01",
            "birth_place": "Город <Тест> & область",
            "doc_series": "1111",
            "doc_num": "222222",
            "doc_date": "2020-01-01",
            "doc_issuer": "000-000",
        }]
        try:
            status, response_body = self.post_soap()
            root = ET.fromstring(response_body)
            fio = root.find(f".//{{{DATA_NS}}}fio")
            place = root.find(f".//{{{DATA_NS}}}birthPlace")

            self.assertEqual(status, 200)
            self.assertEqual(fio.text, 'Тест <admin> & "QA"')
            self.assertEqual(place.text, "Город <Тест> & область")
        finally:
            mock_server.MOCK_PERSONS = original_persons


    def test_response_contract_structure(self):
        """Проверяет структуру SOAP-ответа searchPersonFile по восстановленному контракту."""
        status, response_body = self.post_soap()
        root = ET.fromstring(response_body)

        # 1. SOAP Envelope и Body должны находиться в SOAP 1.1 namespace.
        self.assertEqual(root.tag, f"{{{SOAP_NS}}}Envelope")
        soap_ns = {"soap": SOAP_NS}
        body_elem = root.find("soap:Body", soap_ns)
        self.assertIsNotNone(body_elem, "Тег SOAP Body отсутствует")

        # 2. Элемент ответа использует namespace SOAP-операции.
        ns = {"ws": NP_NS, "u": DATA_NS}
        response_elem = body_elem.find("ws:searchPersonFileResponse", ns)
        self.assertIsNotNone(response_elem, "Элемент searchPersonFileResponse не найден")

        # 3. Записи и поля данных используют namespace UMMS NP.
        person_files = response_elem.findall(".//u:personFile", ns)
        self.assertGreater(len(person_files), 0, "Список personFile пуст или отсутствует")

        first_person = person_files[0]
        fio_elem = first_person.find("u:fio", ns)
        self.assertIsNotNone(fio_elem, "Поле fio отсутствует")
        self.assertTrue(fio_elem.text and fio_elem.text.strip(), "Поле fio пустое")

        doc_elem = first_person.find("u:documentSeriesNumber", ns)
        self.assertIsNotNone(doc_elem, "Поле documentSeriesNumber отсутствует")

        # 4. Счётчик должен совпадать с фактическим количеством записей.
        count_elem = response_elem.find(".//u:countItems", ns)
        self.assertIsNotNone(count_elem, "Поле countItems отсутствует")
        self.assertEqual(int(count_elem.text), len(person_files))

        self.assertEqual(status, 200)
    def test_process_s2_business_error(self):
        """processS2: причина замены без newPersonData → SOAP Fault (HTTP 500)."""
        request = (
            '<?xml version="1.0"?>'
            '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">'
            '<soap:Body>'
            '<processS2 xmlns="http://ws.np.integration.umms.fms.gov.ru/" '
            'xmlns:u="http://umms.fms.gov.ru/integration/np">'
            '<arg0><u:reason>замена документа</u:reason></arg0>'
            '</processS2>'
            '</soap:Body></soap:Envelope>'
        ).encode("utf-8")

        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/mock",
            data=request,
            headers={"Content-Type": "text/xml; charset=utf-8"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                status, body = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, body = e.code, e.read()

        self.assertEqual(status, 500, f"expected HTTP 500, got {status}")
        root = ET.fromstring(body)
        fault = root.find(
            "{http://schemas.xmlsoap.org/soap/envelope/}Body/"
            "{http://schemas.xmlsoap.org/soap/envelope/}Fault"
        )
        self.assertIsNotNone(fault, "SOAP Fault not found in response")
        faultstring = fault.findtext(
            "{http://schemas.xmlsoap.org/soap/envelope/}faultstring"
        )
        self.assertIsNotNone(faultstring)
        self.assertIn("Причина замены документа", faultstring)
        self.assertIn("новые данные не изменены", faultstring)


if __name__ == "__main__":
    unittest.main()
