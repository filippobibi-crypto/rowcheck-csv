# RowCheck CSV

A small, dependency-free Python command-line tool that checks CSV exports before they go into a spreadsheet or analysis. It reports missing or repeated headers, rows with the wrong number of fields, and blank or duplicate identifiers. It never writes to the input file.

## Run

Requires Python 3.9 or later. No installation needed.

```sh
python3 rowcheck.py examples/library_ok.csv --key item_id --require status
python3 rowcheck.py examples/library_errors.csv --key item_id --require status
python3 -m unittest -v
```

For a semicolon-delimited file, add `--delimiter ';'`. Repeat `--require` for several columns. UTF-8 files with or without a BOM are supported. Record numbers count the header as record 1 and refer to parsed records, not physical lines. Header and key whitespace is trimmed for comparison only; keys are case-sensitive and stay strings.

Exit codes: **0** for no issues, **1** for structural findings, **2** for unreadable CSV or invalid arguments.

RowCheck verifies structure, not the truth or meaning of values. The library records in `examples/` are fictional. No uploads, telemetry or network access.

## License

Apache License 2.0. See [LICENSE](LICENSE).
