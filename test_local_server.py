import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import local_server as server


class SetupTests(unittest.TestCase):
    def test_repair_retry_and_offline_reuse(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            files = {"model": (4, hashlib.sha256(b"good").hexdigest())}
            with (
                patch.multiple(server, CACHE=root, FILES=files, ERROR=root / "error"),
                patch.object(server.urllib.request, "urlopen") as fetch,
            ):
                fetch.side_effect = [
                    io.BytesIO(b"bad"),
                    io.BytesIO(b"good"),
                    io.BytesIO(b"good"),
                ]
                with self.assertRaises(ValueError):
                    server.setup()
                self.assertFalse((root / "model").exists())
                self.assertFalse((root / "model.part").exists())
                server.setup()
                server.setup()
                self.assertEqual(fetch.call_count, 2)
                (root / "model").write_bytes(b"oops")
                server.setup()
                self.assertEqual((root / "model").read_bytes(), b"good")
