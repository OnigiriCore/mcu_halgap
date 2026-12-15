"""Run from the repository root: python3 -m unittest discover -s tests -v"""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "halgap.py"
REPORTER = ROOT / "tools" / "migration_accelerator.py"
DEMO = ROOT / "examples" / "logger"


class HalGapTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.project = self.work / "project_name_canary"
        self.project.mkdir()

    def invoke(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", *args], cwd=self.work,
            capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        return result.stdout

    def source(self, code):
        (self.project / "filename_canary.c").write_text(code, encoding="utf-8")

    def test_demo(self):
        report = self.invoke(CLI, DEMO, "--explain")
        self.assertTrue(report.startswith("NEEDS_ADAPTATION"))
        self.assertRegex(report, r"AUTO\s+HAL_GPIO_TogglePin")
        self.assertRegex(report, r"NEEDS_DMA_BACKEND\s+HAL_SPI_Transmit_DMA")
        self.assertRegex(report, r"NEEDS_ADAPTATION\s+HAL_IWDG_Refresh")
        self.assertIn("polling is not accepted", report)
        self.invoke(CLI, DEMO, "--strict", expected=1)

    def test_no_false_success_on_empty_input(self):
        self.source('/* HAL_GPIO_Init(); */\nconst char *s = "HAL_IWDG_Refresh()";')
        report = self.invoke(CLI, self.project, "--strict", expected=1)
        self.assertIn("INSUFFICIENT_EVIDENCE", report)
        self.assertIn("NO_API_EVIDENCE", report)

    def test_mask_changes_the_result(self):
        self.source("HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_2);")
        self.assertTrue(self.invoke(CLI, self.project, "--strict").startswith("AUTO "))
        self.source("HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_2 | GPIO_PIN_5);")
        report = self.invoke(CLI, self.project, "--strict", expected=1)
        self.assertIn("STM32_GPIO_MASK_REVIEW", report)

    def test_missing_directory_is_an_error(self):
        self.invoke(CLI, self.work / "absent", expected=2)

    def test_customer_report(self):
        self.source("// text_canary\nHAL_SPI_Transmit_DMA(&spi, data, 4);")
        out = self.work / "out"
        self.invoke(REPORTER, "customer-report", self.project, "--out", out)
        with zipfile.ZipFile(out / "customer-report-package.zip") as bundle:
            self.assertIsNone(bundle.testzip())
            for name in bundle.namelist():
                self.assertNotIn(b"canary", bundle.read(name))
            content = bundle.read("assessment.customer.json")
            self.assertEqual(content, (out / "assessment.customer.json").read_bytes())
            self.assertEqual(bundle.read("customer-readiness.html"),
                             (out / "customer-readiness.html").read_bytes())
        data = json.loads(content)
        self.assertEqual(data["migration"]["overall_classification"], "NEEDS_DMA_BACKEND")
        self.assertEqual(data["boundaries"]["board_hil"], "NOT_RUN")
        self.assertFalse(data["privacy"]["source_paths_included"])

    def test_upstream_manifest(self):
        lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 10)
        for line in lines:
            expected, path = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected, path)
