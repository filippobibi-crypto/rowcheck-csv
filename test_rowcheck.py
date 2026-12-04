import csv
import tempfile
import unittest
from pathlib import Path

from rowcheck import check


class RowCheckTests(unittest.TestCase):
    def verify(self, payload, *args, **kwargs):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "test.csv"
            path.write_bytes(payload.encode("utf-8"))
            before = path.read_bytes()
            try:
                return check(path, *args, **kwargs)
            finally:
                self.assertEqual(path.read_bytes(), before)

    def test_bom_semicolon_and_quoted_newline(self):
        self.assertEqual(self.verify('\ufeffid;note\nX1;"a\nb"\n', "id", ["note"], ";"), [])

    def test_missing_header(self):
        self.assertEqual(self.verify("", "id"), ["missing header"])

    def test_duplicate_header(self):
        self.assertEqual(self.verify("id,id\nX,Y\n", "id"), ["duplicate column names"])

    def test_missing_columns(self):
        self.assertEqual(self.verify("note\nhello\n", "id", ["status"]),
                         ["missing columns: id, status"])

    def test_keys_and_row_shape(self):
        self.assertEqual(self.verify("id,name\nX,A\n X ,B\n ,C\nY\n", "id"),
                         ["record 3: duplicate key (first at record 2)",
                          "record 4: blank key",
                          "record 5: expected 2 fields, found 1"])

    def test_zero_and_leading_zero_are_distinct(self):
        self.assertEqual(self.verify("id\n0\n00\n", "id"), [])

    def test_malformed_quoted_field(self):
        with self.assertRaises(csv.Error):
            self.verify('id,name\nX,"unterminated\n', "id")


if __name__ == "__main__":
    unittest.main()
