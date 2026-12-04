"""Check the shape and identifiers of a CSV without rewriting the file."""
import argparse
import csv
from pathlib import Path
import sys


def check(path, key, required=(), delimiter=","):
    """Return messages. Record positions count logical rows, not physical lines."""
    findings = []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, delimiter=delimiter, strict=True)
        headers = next(rows, None)
        if not headers:
            return ["missing header"]
        headers = [field.strip() for field in headers]
        if "" in headers:
            findings.append("blank column name")
        if len(set(headers)) != len(headers):
            findings.append("duplicate column names")
        missing = sorted({key, *required} - set(headers))
        if missing:
            findings.append("missing columns: " + ", ".join(missing))
        if findings:
            return findings
        seen = {}
        index = headers.index(key)
        for position, row in enumerate(rows, start=2):
            if len(row) != len(headers):
                findings.append(f"record {position}: expected {len(headers)} fields, found {len(row)}")
                continue
            value = row[index].strip()
            if not value:
                findings.append(f"record {position}: blank key")
            elif value in seen:
                findings.append(f"record {position}: duplicate key (first at record {seen[value]})")
            else:
                seen[value] = position
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--key", required=True, help="Name of the unique identifier column")
    parser.add_argument("--require", action="append", default=[], metavar="COLUMN")
    parser.add_argument("--delimiter", default=",")
    args = parser.parse_args()
    if len(args.delimiter) != 1 or args.delimiter in ('\r', '\n', '\x00', '"'):
        parser.error("--delimiter must be one character other than a line break, NUL or double quote")
    try:
        problems = check(args.csv_file, args.key, args.require, args.delimiter)
    except (OSError, UnicodeError, csv.Error) as error:
        print(f"Cannot read CSV: {error}", file=sys.stderr)
        return 2
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("OK: no structural issues found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
