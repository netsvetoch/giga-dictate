import hashlib
import io
import unittest
from unittest.mock import patch

import updates


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.asset = dict(name="giga-dictate_1.10.0_amd64.deb", state="uploaded",
                          digest="sha256:" + hashlib.sha256(b"package").hexdigest())
        self.release = dict(tag_name="v1.10.0", draft=False, prerelease=False,
                            assets=[self.asset])

    def test_versions(self):
        self.assertEqual(updates.candidate("1.9.9", self.release)[0], "1.10.0")
        for current in ["1.10.0", "2.0.0"]:
            self.assertIsNone(updates.candidate(current, self.release))

    def test_unverified_release(self):
        for change in [dict(prerelease=True), dict(draft=True), dict(assets=[]),
                       dict(tag_name="v../foo"), dict(assets=[dict(self.asset, digest=None)])]:
            with self.assertRaises(ValueError):
                updates.candidate("1.0.0", dict(self.release, **change))

    @patch("updates.subprocess.run")
    @patch("updates.urlopen")
    def test_install(self, download, run):
        package = updates.candidate("1.0.0", self.release)
        with self.assertRaises(ValueError):
            updates.install(package, "1.9.0")
        download.assert_not_called()
        download.return_value = io.BytesIO(b"damaged")
        with self.assertRaises(ValueError):
            updates.install(package, "1.10.0")
        run.assert_not_called()
        download.return_value = io.BytesIO(b"package")
        updates.install(package, "1.10.0")
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0][0], "/usr/bin/apt-get")
