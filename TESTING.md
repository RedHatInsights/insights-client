# Testing `insights-client`

After installing the prerequisites, you can run the unit test suite using `pytest`:

```shell
$ python3 -m pip install -r src/insights_client/tests/requirements.txt
$ python3 -m pytest src/insights_client/tests
```

## Integration test configuration

Integration tests download a sanitized `settings.toml` from `SETTINGS_URL`
(see `systemtest/tests/integration/test.sh`). The served file carries
non-secret values directly and secret values as `@vault:` sentinels,
resolved at config load by pytest-client-tools through the Vault AppRole
delivered as encrypted Testing Farm secrets; `PYTEST_CLIENT_TOOLS_*`
environment variables override the resolved values for local runs and real
environments. See "Integration test configuration" in
[README.md](README.md) for the full details.

## Specifying the egg

By default, we are using the `rpm.egg` to run insights-client test suite.
By pointing the `EGG` environment variable to a different path, you can test custom eggs (the upstream HEAD, for example).

For each qualification branch, document the minimum supported Insights Core
version. Prefer branch-specific expectations when the branch floor includes a
behavior fix; keep a `core_version` fork only when its threshold is above that
floor, with a comment explaining why both behaviors remain supported. Preserve
egg runtime and file-presence checks on egg branches.

## CI

The unit tests are also run by GitHub Actions.

## Cloud Inventory dependent tests

Some integration tests call cloud Inventory/Advisor APIs via
`wait_for_inventory()` / `wait_for_advisor()` (from pytest-client-tools). Those
helpers retry until timeout when stage returns 401/5xx, which makes Satellite
and insights-core-assets runs hang or ERROR on service/auth noise rather than
client regressions.

Those tests are marked `requires_cloud_inventory` and call
`ensure_cloud_inventory()` from `integration-tests/cloud_inventory.py`
immediately before waiting on Inventory/Advisor:

| Test | File |
|------|------|
| `test_ultralight_checkin` | `integration-tests/test_checkin.py` |
| `test_insights_details_file_exists` | `integration-tests/test_client.py` |
| `test_set_ansible_host_info` | `integration-tests/test_client_options.py` |
| `test_check_show_results` | `integration-tests/test_client_options.py` |

### Skip vs xfail semantics

`ensure_cloud_inventory()` probes Inventory with the consumer cert against the
same services API host the wait helpers use:

- **Skip** — first HTTP 401/500/502/503/504 in the session skips that test and
  every later `requires_cloud_inventory` test, with a clear reason (for example
  `cloud inventory auth unavailable: HTTP 401`). Unmarked tests still run.
- **Xfail** — if a probe earlier in the session succeeded and a later probe
  returns 401/5xx (for example stage flapping mid-run), that individual test is
  reported as xfailed instead of hanging in `loop_until` until timeout which
  should help with stage Inventory auth failures.

## Deployment markers

`satellite_unsafe` is registered in `pytest.ini`. A new tier1 test runs on the periodic until it is marked. The satellite periodic runs `-m "tier1 and not satellite_unsafe"`.

Mark a tier1 test when it does not belong on that periodic:

- `satellite_unsafe` — the test calls cloud Inventory or Advisor (`external_inventory`, `ensure_cloud_inventory`, `wait_for_inventory`, `wait_for_advisor`).

Proxy registration, proxy connection, and `test_official_playbook` are marked with it. Compliance tests skip when `oscap` is absent.
