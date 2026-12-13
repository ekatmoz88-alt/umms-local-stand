import os, threading, unittest, urllib.request
from http.server import HTTPServer
import mock_server

try:
    from lxml import etree
    OK = True
except ImportError:
    etree, OK = None, False

@unittest.skipUnless(OK, "lxml not installed")
class TestXSD(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), mock_server.Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_xsd(self):
        xml = b'<?xml version="1.0"?><soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"><soap:Body><searchPersonFile xmlns="http://ws.np.integration.umms.fms.gov.ru/"/></soap:Body></soap:Envelope>'
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/mock", data=xml, headers={"Content-Type": "text/xml; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=5) as r:
            resp = r.read()
        xsd = os.path.join(os.path.dirname(__file__), "..", "docs", "schema", "searchPersonFile.xsd")
        schema = etree.XMLSchema(etree.parse(xsd))
        body = etree.fromstring(resp).find("{http://schemas.xmlsoap.org/soap/envelope/}Body")
        self.assertTrue(schema.validate(body[0]), str(schema.error_log))
