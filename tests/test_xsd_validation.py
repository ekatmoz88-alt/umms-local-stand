import unittest
import os
import threading
import urllib.request
from http.server import HTTPServer

import mock_server

try:
    from lxml import etree
    LXML_AVAILABLE = True
except ImportError:
    LXML_AVAILABLE = False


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
        cls.thread.join(timeout=2)

    def _post(self, body: bytes):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/mock",
            data=body,
            headers={"Content-Type": "text/xml; charset=utf-8", "SOAPAction": '""'},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read()

    @unittest.skipUnless(LXML_AVAILABLE, "lxml not installed")
    def test_response_matches_xsd(self):
        body = (
            '<?xml version="1.0"?>'
            '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">'
            '<soap:Body>'
            '<searchPersonFile xmlns="http://ws.np.integration.umms.fms.gov.ru/"/>'
            '</soap:Body></soap:Envelope>'
        ).encode()
        status, xml_bytes = self._post(body)
        self.assertEqual(status, 200)

        xsd_path = os.path.join(
            os.path.dirname(__file__), "..", "docs", "schema", "searchPersonFile.xsd"
        )
        xsd_doc = etree.parse(xsd_path)
        schema = etree.XMLSchema(xsd_doc)

        root = etree.fromstring(xml_bytes)
        soap_body = root.find(
            "{http://schemas.xmlsoap.org/soap/envelope/}Body"
        )
        self.assertTrue(
            schema.validate(soap_body[0]),
            f"XSD validation failed: {schema.error_log}",
        )


if __name__ == "__main__":
    unittest.main()
