import unittest
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from mock_server import Handler, OPERATIONS, SOAP_NS, UMMS_NS


class SoapMockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def post(self, operation, namespace=UMMS_NS):
        xml = (
            f'<soap:Envelope xmlns:soap="{SOAP_NS}" xmlns:umms="{namespace}">'
            f"<soap:Body><umms:{operation}/></soap:Body></soap:Envelope>"
        ).encode()
        request = Request(self.base + "/mock", data=xml, headers={
            "Content-Type": "text/xml; charset=utf-8",
            "SOAPAction": f'"{UMMS_NS}{operation}"',
        })
        return urlopen(request, timeout=3).read()

    def test_all_nine_operations_return_soap_envelopes(self):
        self.assertEqual(len(OPERATIONS), 9)
        for operation in sorted(OPERATIONS):
            with self.subTest(operation=operation):
                response = self.post(operation)
                self.assertIn(b"Envelope", response)
                self.assertIn(f"{operation}Response".encode(), response)

    def test_health_endpoint(self):
        self.assertEqual(urlopen(self.base + "/health", timeout=3).status, 200)

    def test_unknown_operation_is_rejected(self):
        with self.assertRaises(HTTPError) as caught:
            self.post("notAnUmmsOperation")
        self.assertEqual(caught.exception.code, 404)

    def test_wrong_namespace_is_rejected(self):
        with self.assertRaises(HTTPError) as caught:
            self.post("getCountryDictionary", "urn:wrong")
        self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
