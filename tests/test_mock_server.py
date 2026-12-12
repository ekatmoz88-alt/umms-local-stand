import os
import sys
import threading
import unittest
import urllib.request
from http.server import HTTPServer
from xml.etree import ElementTree as ET

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import mock_server


SOAP_NS = "http://schemas.xmlsoap.org/soap/envelope/"
DATA_NS = "http://umms.fms.gov.ru/integration/np"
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
        self.assertEqual(names, ["Иванов Иван Иванович", "Петров Петр Петрович"])
        count = root.find(f".//{{{DATA_NS}}}countItems")
        self.assertEqual(count.text, "2")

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


if __name__ == "__main__":
    unittest.main()
