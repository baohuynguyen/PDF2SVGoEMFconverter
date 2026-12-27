"""Simulate CLI variants and missing dependencies without modifying Windows."""
import unittest
from unittest.mock import patch
import converter as c


FLAGS = ("--pdf-poppler --export-filename=FILE --export-plain-svg "
         "--export-area-page --export-area-drawing")


class Compatibility(unittest.TestCase):
    def setUp(self):
        c.detect.cache_clear()
        self.addCleanup(c.detect.cache_clear)

    def test_options(self):
        self.assertEqual(c.select_option("1.0", FLAGS + " --pdf-page=PAGE"), "--pdf-page")
        self.assertEqual(c.select_option("1.4", FLAGS + " --pdf-page --pages=PAGE"), "--pages")
        for version, flags in [("0.92", FLAGS + " --pages"), ("1.2", FLAGS),
                               ("1.3", FLAGS.replace("--pdf-poppler", "--pages"))]:
            with self.assertRaises(RuntimeError):
                c.select_option(version, flags)

    def test_old_python(self):
        with patch.object(c.sys, "version_info", (3, 8)), patch.object(c, "python_info", return_value="3.8"):
            with self.assertRaisesRegex(RuntimeError, "3.9"):
                c.detect()

    @patch.object(c, "engine", return_value=c.Path("inkscape.exe"))
    @patch.object(c, "load_poppler", side_effect=OSError("Missing DLL"))
    def test_missing_libraries(self, *_):
        for fallback in (None, "pdfinfo.exe"):
            with patch.object(c.shutil, "which", return_value=fallback), patch.object(
                    c, "probe", side_effect=["Inkscape 1.1", FLAGS + " --pdf-page=PAGE"]):
                if fallback:
                    self.assertEqual(c.detect()[2:4], ("--pdf-page", fallback))
                else:
                    with self.assertRaisesRegex(RuntimeError, "Missing DLL"):
                        c.detect()

    def test_invalid_override(self):
        with patch.dict(c.os.environ, INKSCAPE_EXE=str(c.ROOT / "missing-engine.exe")):
            with self.assertRaisesRegex(FileNotFoundError, "INKSCAPE_EXE"):
                c.detect()
