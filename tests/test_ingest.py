import io
import tempfile
import unittest
from pathlib import Path

from pipeline.ingest import TABLES, csv_rows, input_paths


class CsvTests(unittest.TestCase):
    def test_reordered_columns_and_multiline(self):
        stream = io.StringIO('ignored,b,a\n"primeira\nsegunda",,123\n')
        self.assertEqual(list(csv_rows(stream, ("a", "b"), "sample")), [("123", None)])

    def test_invalid_csv(self):
        cases = [
            ("b,c\n1,2\n", "cabeçalho"),
            ("a,a\n1,2\n", "cabeçalho"),
            ("a\n", "sem dados"),
            ("a\n1,2\n", "linha 2"),
        ]
        for content, message in cases:
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, message):
                list(csv_rows(io.StringIO(content), ("a",), "sample"))

    def test_missing_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(FileNotFoundError, "olist_orders_dataset.csv"):
                input_paths(folder)

    def test_expected_files(self):
        with tempfile.TemporaryDirectory() as folder:
            for table in TABLES:
                (Path(folder) / f"olist_{table}_dataset.csv").touch()
            self.assertEqual(set(input_paths(folder)), set(TABLES))
