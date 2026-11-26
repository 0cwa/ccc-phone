# Future field observations

This directory starts without completed field tests. The initial research did not test hardware or a live network.

1. Copy `templates/field_test_record.template.json` to a non-identifying filename such as `observations/lab-example-001.json` when an authorized test is actually being recorded.
2. Follow `docs/testing.md` and fill in the exact configuration, scope, feature outcomes, and sanitized evidence references. Keep actual credentials and private subscriber/device identifiers outside Git.
3. Validate the record from the repository root:

```sh
python3 scripts/validate_kb.py --require-schema --field-test observations/lab-example-001.json
```

4. Review that the evidence references resolve, dates and prerequisites make sense, and the record contains no secrets. Schema validity alone cannot establish that a test occurred.
5. Promote a supported finding deliberately into `data/claims.json` or the curated observation set, with an appropriate source entry and explicit event/configuration/feature qualification. Retain the original field record as evidence.
6. Rebuild and run all checks in [CONTRIBUTING.md](../CONTRIBUTING.md).

The default repository validation checks the template and every nested `observations/**/*.json` file, including in CI. Passing `--field-test` selects exactly the records named on the command line.

The current query tool searches claims and linked sources, and the generated graph includes the curated observations. Adding an arbitrary JSON field record here does not automatically add it to those retrieval outputs. This keeps unreviewed observations separate from the curated research.
