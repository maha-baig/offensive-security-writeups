"""Tests for scripts/check_secrets.py and scripts/check_links.py.

Run: python -m unittest discover -s tests -v

Test secrets are built at runtime so this file never contains a real-looking secret itself.
"""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses need the module registered while it executes
    spec.loader.exec_module(module)
    return module


secrets = load("check_secrets")
links = load("check_links")


def rules_hit(text):
    return {f.rule for f in secrets.scan_text("x.md", text)}


class SecretScanTests(unittest.TestCase):
    def test_platform_flag(self):
        self.assertIn("ctf-flag", rules_hit("the flag is " + "HTB" + "{s0me_fl4g_value}"))

    def test_htb_hex_flag(self):
        self.assertIn("hex32", rules_hit("user.txt: " + "0123456789abcdef" * 2))

    def test_bandit_password(self):
        self.assertIn("bandit-style-password", rules_hit("bandit1 " + "aB3dE5gH7jK9mN1p" + "Q3sT5vW7yZ9bC1dE"))

    def test_private_key(self):
        self.assertIn("private-key", rules_hit("-----BEGIN " + "OPENSSH PRIVATE KEY-----"))

    def test_shadow_hash(self):
        self.assertIn("unix-crypt-hash", rules_hit("root:" + "$6$" + "saltsalt$" + "A" * 40 + ":19000"))

    def test_jwt(self):
        token = "eyJ" + "hbGciOiJIUzI1NiJ9" + "." + "eyJ" + "zdWIiOiJ3aWVuZXIifQ" + "." + "sig_value"
        self.assertIn("jwt", rules_hit("Cookie: session=" + token))

    def test_password_assignment_is_warning(self):
        findings = secrets.scan_text("x.md", "password: " + "hunter22")
        self.assertEqual([f.level for f in findings], ["WARN"])

    def test_redacted_password_is_fine(self):
        self.assertEqual(rules_hit("password: [REDACTED]"), set())

    def test_windows_path_warning(self):
        self.assertIn("windows-user-path", rules_hit("saved to " + "C:" + "\\Users\\" + "someone\\Desktop"))

    def test_allow_marker(self):
        self.assertEqual(rules_hit("0123456789abcdef" * 2 + " <!-- secret-scan: allow -->"), set())

    def test_clean_prose(self):
        text = ("I used a UNION-based payload to read the users table. "
                "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H, CWE-89, T1190.")
        self.assertEqual(rules_hit(text), set())

    def test_output_is_masked(self):
        finding = secrets.scan_text("x.md", "0123456789abcdef" * 2)[0]
        self.assertNotIn("0123456789abcdef", str(finding))

    def test_image_metadata(self):
        jpeg_with_exif = b"\xff\xd8\xff\xe1\x00\x10Exif\x00\x00II*\x00"
        self.assertEqual(len(secrets.scan_image("a.jpg", jpeg_with_exif)), 1)
        self.assertEqual(secrets.scan_image("a.png", b"\x89PNG\r\n\x1a\nIHDR"), [])


class LinkCheckTests(unittest.TestCase):
    def test_broken_and_good_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "web").mkdir()
            (root / "web" / "lab.md").write_text("# lab", encoding="utf-8")
            (root / "README.md").write_text(
                "[ok](web/lab.md) [anchor](web/lab.md#dead-ends) [ext](https://example.com) "
                "[bad](web/missing.md)\n```\n[ignored](in/code/fence.md)\n```\n",
                encoding="utf-8")
            problems = links.check(root)
            self.assertEqual(len(problems), 1)
            self.assertIn("web/missing.md", problems[0])


if __name__ == "__main__":
    unittest.main()
