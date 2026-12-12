import threading
import unittest
import urllib.request
from http.server import HTTPServer

import mock_server


class MockTest(unittest.TestCase):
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

    def _post(self, body: bytes) -> tuple[int, bytes, str]:
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/mock",
            data=body,
            headers={"Content-Type": "text/xml; charset=utf-8", "SOAPAction": '""'},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers.get("Content-Type", "")

    @staticmethod
    def _envelope(op: str, arg_xml: str = "") -> bytes:
        return (
            f'<?xml version="1.0"?>'
            f'<soap:Envelope xmlns:soap="{mock_server.SOAP_ENV_NS}" '
            f'xmlns:np="{mock_server.NP_NS}">'
            f'<soap:Body><np:{op}>{arg_xml}</np:{op}></soap:Body>'
            f'</soap:Envelope>'
        ).encode()

    def test_every_operation_returns_200(self):
        for op in mock_server.OPERATIONS:
            with self.subTest(op=op):
                status, body, ctype = self._post(self._envelope(op))
                self.assertEqual(status, 200)
                self.assertIn(b"Envelope", body)
                self.assertIn(b"{0}Response".format(op.encode()), body)
                self.assertIn(mock_server.NP_NS.encode(), body)

    def test_country_dictionary_shape(self):
        status, body, _ = self._post(self._envelope("getCountryDictionary"))
        self.assertEqual(status, 200)
        # unqualified out, country в umms-np, type/value в core
        self.assertIn(b"<out>", body)
        self.assertIn(b"u:country", body)  # ns в префиксе родителя
        self.assertIn(mock_server.UMMS_NP_NS.encode(), body)
        self.assertIn(mock_server.CORE_NS.encode(), body)

    def test_unknown_operation_returns_fault(self):
        env = (
            f'<?xml version="1.0"?>'
            f'<soap:Envelope xmlns:soap="{mock_server.SOAP_ENV_NS}" '
            f'xmlns:np="{mock_server.NP_NS}">'
            f'<soap:Body><np:deleteEverything/></soap:Body></soap:Envelope>'
        ).encode()
        status, body, _ = self._post(env)
        self.assertEqual(status, 400)
        self.assertIn(b"Fault", body)
        self.assertIn(b"Unknown operation", body)

    def test_malformed_xml_returns_fault(self):
        status, body, _ = self._post(b"not xml")
        self.assertEqual(status, 400)
        self.assertIn(b"Fault", body)

    def test_wrong_namespace_rejected(self):
        env = (
            f'<?xml version="1.0"?>'
            f'<soap:Envelope xmlns:soap="{mock_server.SOAP_ENV_NS}">'
            f'<soap:Body><getPersonAddresses xmlns="wrong"/></soap:Body>'
            f'</soap:Envelope>'
        ).encode()
        status, body, _ = self._post(env)
        self.assertEqual(status, 400)
        self.assertIn(b"Wrong operation namespace", body)

    def test_arg0_null_accepted(self):
        # клиент на CLR-дефолтах может прислать nil
        arg = '<arg0 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:nil="true"/>'
        status, body, _ = self._post(self._envelope("getPersonAddresses", arg))
        self.assertEqual(status, 200)
        self.assertIn(b"getPersonAddressesResponse", body)


if __name__ == "__main__":
    unittest.main()
