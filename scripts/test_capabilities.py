"""Validate both published matrices and the package-management channel contracts."""
from pathlib import Path
import unittest
from capability_catalog import CHANNELS, CONNECT, CONNECT_ROWS, RUNTIME, RUNTIME_ROWS, ROW_LEVEL
from render_capabilities import render


class CapabilityMatrixTest(unittest.TestCase):
    def test_public_pages_match_the_bilingual_catalog(self):
        root = Path(__file__).resolve().parents[1]
        for lang, file in (("zh", "capabilities.html"), ("en", "capabilities.en.html")):
            self.assertEqual((root / file).read_text(encoding="utf-8"), render(lang))
        for title, columns, rows in (("Apps & host", RUNTIME, RUNTIME_ROWS),
                                     ("System & session connectors", CONNECT, CONNECT_ROWS)):
            self.assertEqual(len(rows), len(ROW_LEVEL[title]))
            self.assertEqual(len(columns), len(set(columns)))
            self.assertTrue(set(columns).issubset(CHANNELS))
            for zh, en, flags, names, desc, english in rows:
                self.assertEqual(len(flags), len(columns), en)
                self.assertTrue(set(flags) <= set("YPNU"))
                self.assertTrue(all((zh, en, names, desc, english)))

    def test_package_routes_distinguish_file_transfer_from_grants(self):
        for key in ("agent_app_clone", "agent_app_uninstall", "agent_app_clear_data",
                    "agent_app_install_uri", "wait_for_state"):
            rows = [row for row in RUNTIME_ROWS if key in row[3]]
            self.assertEqual(len(rows), 1, key)
            self.assertEqual(set(rows[0][2]), {"Y"}, key)
        files, = (row for row in RUNTIME_ROWS if "installApkFiles" in row[3])
        self.assertEqual({route for route, flag in zip(RUNTIME, files[2]) if flag == "Y"},
                         {"fn", "shell", "aidl", "device", "socket", "adb"})


if __name__ == "__main__":
    unittest.main()
