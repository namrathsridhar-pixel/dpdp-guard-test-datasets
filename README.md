# DPDP Guard test datasets

Reproducible synthetic data for testing privacy discovery, sampling limits and remediation. No production data or government records are included.

## Academy · public-sector learning platform

The default fixture has 120,000 fictional officials, 34 tables and 8,246,638 rows. It includes course activity, transfers, consent history, notifications, test payment markers and deliberate false-positive cases.

### Generate locally

Use Python 3.12 for the reference build. No Python packages are required.

```sh
git clone https://github.com/namrathsridhar-pixel/dpdp-guard-test-datasets.git
cd dpdp-guard-test-datasets/learning-platform
python generate.py
```

Open `Academy.db` read-only for SQLite benchmarks. For the DPDP Guard dashboard, run `python lab.py start` with Docker Desktop running. It creates a local PostgreSQL lab with a read-only scanner account. Run `python lab.py stop` to discard the container.

### Test a fix

1. Scan the original database and run [checks.sql](learning-platform/checks.sql) to establish the expected counts.
2. Run `python lab.py sqlite-fixed` to create a separate corrected database, or `python lab.py fix` for the disposable PostgreSQL lab.
3. Scan again using the same mode. Compare findings against the [scenario guide](learning-platform/README.md#4-what-to-demonstrate). A small sample can miss the rare marker.

See the [setup guide](learning-platform/README.md), [data dictionary](learning-platform/DataDictionary.csv) and [release downloads](https://github.com/namrathsridhar-pixel/dpdp-guard-test-datasets/releases). Use only synthetic data. Never run the remediation script on production systems.
