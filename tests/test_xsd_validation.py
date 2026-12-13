import unittest
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from lxml import etree
import mock_server

class TestXSDValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), mock_server.Handler)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_response_matches_xsd(self):
        body = (b'<?xml version="1.0"?><soap:Envelope '
                b'xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">'
                b'<soap:Body><searchPersonFile '
                b'xmlns="http://ws.np.integration.umms.fms.gov.ru/"/>'
                b'</soap:Body></soap:Envelope>')
        req = Request(self.base + "/mock", data=body,
                      headers={"Content-Type": "text/xml; charset=utf-8"})
        with urlopen(req) as r:
            xml_doc = ET.fromstring(r.read())
        root = etree.fromstring(ET.tostring(xml_doc))
        ns = {"soap": "http://schemas.xmlsoap.org/soap/envelope/"}
        body_elem = root.find(".//soap:Body", ns)
        schema = etree.XMLSchema(etree.parse("docs/schema/searchPersonFile.xsd"))
        self.assertTrue(schema.validate(body_elem[0]), str(schema.error_log))

if __name__ == "__main__":
    unittest.main()
