# Running beteljira

Integration test docstrings use the betelgeuse-compatible field format.
Test cases and test results are recorded in Jira via
[beteljira](https://github.com/RedHatQE/beteljira), the Betelgeuse successor.
The Jira upload itself runs in CI, not from this directory.

### Docs:
https://github.com/RedHatQE/beteljira

## Validating docstrings

`beteljira validate` checks the test docstrings without touching Jira:

```console
$ python3 -m pip install git+https://github.com/RedHatQE/beteljira.git@main
$ beteljira validate ./integration-tests/
```

This is also enforced by the `docstring_validation` GitHub workflow on pull
requests that touch `integration-tests/`.

## Test docstrings

Every test carries a betelgeuse-compatible docstring with at least:

- `:id:` — a unique UUID. This is a stable Jira lookup key; do not change an
  existing unique `:id:`.
- `:title:` — a short human-readable title.

`:id:` values must be unique across the suite. beteljira reads these fields
to create/update Jira Test Cases and to record Test Results.
