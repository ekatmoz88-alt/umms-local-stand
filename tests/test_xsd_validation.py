import os
import threading
import unittest
import urllib.request
from http.server import HTTPServer
from xml.etree import ElementTree as ET

import mock_server

SOAP_NS = "http://schemas.xmlsoap.org/soap/envelope/"
WS_NS = "urn:example:umms:ws"


class TestMockXsd(unittest.TestCase):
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

    def test_search_person_file_response_matches_mock_xsd(self):
        try:
            from lxml import etree
        except ImportError:
            self.skipTest("lxml not installed")

        request_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="{SOAP_NS}">
  <soap:Body>
    <searchPersonFile xmlns="{WS_NS}"><arg0><in/></arg0></searchPersonFile>
  </soap:Body>
</soap:Envelope>""".encode("utf-8")

        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/mock",
            data=request_xml,
            headers={"Content-Type": "text/xml; charset=utf-8"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            payload = response.read()

        schema_dir = os.path.join(os.path.dirname(__file__), "..", "docs", "schema")
        schema = etree.XMLSchema(etree.parse(os.path.join(schema_dir, "searchPersonFile.xsd")))
        root = etree.fromstring(payload)
        body = root.find(f"{{{SOAP_NS}}}Body")
        self.assertIsNotNone(body)
        self.assertTrue(schema.validate(body[0]), str(schema.error_log))


if __name__ == "__main__":
    unittest.main()
