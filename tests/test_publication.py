from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("publication_guard", ROOT / "scripts/check_publication.py")
GUARD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GUARD)


class PublicationGuardTests(unittest.TestCase):
    def test_approved_attribution_and_mathematics(self) -> None:
        text = b"https://github.com/liutingqiu/P-vs-NP-Public  r(d+1)>=L  contributors@example.invalid"
        self.assertEqual(GUARD.scan_content("README.md", text), [])

    def test_local_path_and_network_details_rejected(self) -> None:
        path = "/" + "home/" + "sample-user/project"
        address = ".".join(["127", "0", "0", "1"])
        findings = GUARD.scan_content("notes.md", (path + " " + address).encode())
        self.assertIn("local absolute path", findings)
        self.assertIn("private network address", findings)

    def test_credentials_and_local_configuration_rejected(self) -> None:
        token = "ghp" + "_" + "a" * 30
        self.assertIn("GitHub credential", GUARD.scan_content("data.json", token.encode()))
        self.assertIn("local-only filename", GUARD.scan_content("publication-config.json", b"{}"))

    def test_private_source_and_email_rejected(self) -> None:
        private_url = "https://github.com/liutingqiu/" + "P-vs-NP" + ".git"
        private_email = "sample-person" + "@" + "mail.example.org"
        findings = GUARD.scan_content("notes.md", (private_url + " " + private_email).encode())
        self.assertIn("private source address", findings)
        self.assertIn("non-public email address", findings)

    def test_metadata_dates_and_private_identity_rejected(self) -> None:
        metadata = ["Public contributors", "contributors@example.invalid"] * 2
        metadata += ["2026-12-04T12:00:00+00:00"] * 2 + ["Release"]
        self.assertEqual(GUARD.metadata_errors("\0".join(metadata).encode()), [])
        metadata[4] = "2026-12-04T20:00:00+08:00"
        self.assertIn("commit dates must use UTC", GUARD.metadata_errors("\0".join(metadata).encode()))

    def test_wrong_push_destination_and_unsafe_allowlist_rejected(self) -> None:
        self.assertTrue(GUARD.check_push("https://example.org/other.git"))
        with self.assertRaises(ValueError):
            GUARD.approved_paths(b'{"approved_public_files":["provenance/public-files.json","../outside"]}')
        with self.assertRaises(ValueError):
            GUARD.approved_paths(b'{"approved_public_files":["provenance/public-files.json","provenance/public-files.json"]}')


if __name__ == "__main__":
    unittest.main()
