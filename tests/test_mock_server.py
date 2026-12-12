import unittest
import threading
import urllib.request
from http.server import HTTPServer
import sys
import os

# Добавляем текущую директорию в путь, чтобы найти mock_server.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import mock_server

class TestMockServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Запускаем сервер в фоновом потоке на свободном порту
        cls.server = HTTPServer(("127.0.0.1", 0), mock_server.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_search_person_file(self):
        url = f"http://127.0.0.1:{self.port}/mock"
        headers = {"Content-Type": "text/xml; charset=utf-8"}
        body = b'<?xml version="1.0"?><soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"><soap:Body><searchPersonFile xmlns="http://ws.np.integration.umms.fms.gov.ru/"/></soap:Body></soap:Envelope>'
        
        req = urllib.request.Request(url, data=body, headers=headers)
        with urllib.request.urlopen(req) as response:
            response_text = response.read().decode("utf-8")
            
            self.assertEqual(response.status, 200)
            self.assertIn("Матюхин", response_text)
            self.assertIn("<u:countItems>4</u:countItems>", response_text)

if __name__ == "__main__":
    unittest.main()
