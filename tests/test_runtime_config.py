import unittest
from pathlib import Path

from mock_server import runtime_config


class RuntimeConfigTests(unittest.TestCase):
    def test_defaults_keep_local_server_loopback_only(self):
        host, port, db_path = runtime_config({})
        self.assertEqual(host, "127.0.0.1")
        self.assertEqual(port, 8099)
        self.assertEqual(db_path, Path("mock_audit.db"))

    def test_environment_can_configure_container_bind_and_persistent_db(self):
        host, port, db_path = runtime_config({
            "UMMS_MOCK_HOST": "0.0.0.0",
            "UMMS_MOCK_PORT": "8099",
            "UMMS_MOCK_DB_PATH": "/data/mock_audit.db",
        })
        self.assertEqual(host, "0.0.0.0")
        self.assertEqual(port, 8099)
        self.assertEqual(db_path, Path("/data/mock_audit.db"))

    def test_invalid_port_is_rejected(self):
        for value in ("not-a-port", "0", "65536"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    runtime_config({"UMMS_MOCK_PORT": value})

    def test_empty_bind_host_is_rejected(self):
        with self.assertRaises(ValueError):
            runtime_config({"UMMS_MOCK_HOST": "  "})


if __name__ == "__main__":
    unittest.main()
