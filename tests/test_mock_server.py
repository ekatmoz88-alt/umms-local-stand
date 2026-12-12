import unittest
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import mock_server


class MockTest(unittest.TestCase):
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

    def _post(self, body: bytes):
        req = Request(
            self.base + "/mock",
            data=body,
            headers={
                "Content-Type": "text/xml; charset=utf-8",
                "SOAPAction": '""',
            },
            method="POST",
        )
        try:
            with urlopen(req, timeout=5) as r:
                return r.status, r.read()
        except HTTPError as e:
            return e.code, e.read()

    @staticmethod
    def _envelope(op: str, namespace: str | None = None,
                  arg_xml: str = "") -> bytes:
        ns = namespace or mock_server.NP_NS
        return (
            '<?xml version="1.0"?>'
            f'<soap:Envelope xmlns:soap="{mock_server.SOAP_ENV_NS}" '
            f'xmlns:np="{ns}">'
            f'<soap:Body><np:{op}>{arg_xml}</np:{op}></soap:Body>'
            '</soap:Envelope>'
        ).encode()

    def test_every_operation_returns_200(self):
        for op in mock_server.OPERATIONS:
            with self.subTest(op=op):
                status, body = self._post(self._envelope(op))
                self.assertEqual(status, 200)
                self.assertIn(b"Envelope", body)
                self.assertIn(f"{op}Response".encode(), body)
                self.assertIn(mock_server.NP_NS.encode(), body)

    def test_country_dictionary_shape(self):
        status, body = self._post(self._envelope("getCountryDictionary"))
        self.assertEqual(status, 200)
        self.assertIn(b"<out>", body)
        self.assertIn(b"u:country", body)
        self.assertIn(mock_server.UMMS_NP_NS.encode(), body)
        self.assertIn(mock_server.CORE_NS.encode(), body)

    def test_health_endpoint(self):
        with urlopen(self.base + "/health", timeout=3) as r:
            self.assertEqual(r.status, 200)

    def test_unknown_operation_returns_404(self):
        status, body = self._post(self._envelope("notAnUmmsOperation"))
        self.assertEqual(status, 404)
        self.assertIn(b"Fault", body)

    def test_malformed_xml_returns_fault(self):
        status, body = self._post(b"not xml")
        self.assertEqual(status, 400)
        self.assertIn(b"Fault", body)

    def test_wrong_namespace_rejected(self):
        status, body = self._post(
            self._envelope("getCountryDictionary", namespace="urn:wrong"))
        self.assertEqual(status, 400)
        self.assertIn(b"Wrong operation namespace", body)

    def test_arg0_null_accepted(self):
        arg = ('<arg0 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
               'xsi:nil="true"/>')
        status, body = self._post(
            self._envelope("getPersonAddresses", arg_xml=arg))
        self.assertEqual(status, 200)
        self.assertIn(b"getPersonAddressesResponse", body)


if __name__ == "__main__":
    unittest.main()
