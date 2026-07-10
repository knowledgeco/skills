# Invalid fixture strategy

The YAML files in this directory are standalone invalid execution-control documents exercised by the CLI.

Surface-control schemas have large representative examples whose cross-field failures are easiest to hide inside abbreviated fixtures. Their negative fixtures therefore live as explicit mutations of the shipped valid examples in `tests/test_validate_control_files.py`. Each mutation changes only the semantic relationship under test and asserts the exact rejecting diagnostic for:

- surface-audit witness compatibility;
- state-manifest evidence and test-binding completion;
- voice protected-language and term mechanics;
- surface-constitution decision and option references; and
- surface-genealogy nested stable IDs.

This keeps the red fixture anchored to a schema-valid document and prevents an unrelated missing field from making a semantic gate appear effective.
