import unittest
import threading
import urllib.request
from http.server import HTTPServer
from lxml import etree
import mock_server

class TestXSDValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), mock_server.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_response_matches_xsd(self):
        """Проверяет, что ответ mock_server.py валиден по XSD-схеме."""
        url = f"http://127.0.0.1:{self.port}/mock"
        headers = {"Content-Type": "text/xml; charset=utf-8"}
        body = b'''<?xml version="1.0"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body>
<searchPersonFile xmlns="http://ws.np.integration.umms.fms.gov.ru/"/>
</soap:Body>
</soap:Envelope>'''
        
        req = urllib.request.Request(url, data=body, headers=headers)
        with urllib.request.urlopen(req) as response:
            response_text = response.read().decode("utf-8")
        
        # Парсим ответ
        xml_doc = etree.fromstring(response_text.encode("utf-8"))
        
        # Загружаем XSD
        xsd_path = "docs/schema/searchPersonFile.xsd"
        xsd_doc = etree.parse(xsd_path)
        xsd = etree.XMLSchema(xsd_doc)
        
        # Извлекаем содержимое Body (без SOAP-обёртки)
        ns = {"soap": "http://schemas.xmlsoap.org/soap/envelope/"}
        body_elem = xml_doc.find("soap:Body", ns)
        self.assertIsNotNone(body_elem, "SOAP Body не найден")
        
        # Валидируем содержимое Body против XSD
        is_valid = xsd.validate(body_elem[0])
        self.assertTrue(is_valid, f"XSD validation failed: {xsd.error_log}")

if __name__ == "__main__":
    unittest.main()
