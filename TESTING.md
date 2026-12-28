# Testing and validation

Use an isolated test script and explicit recipient selection. Direct-device
cases must keep `notify_devices` explicit and nonempty; the Issue #59
person-only and empty-selection cases intentionally use `notify_people` without
`notify_devices`. Never point live tests at a production script. A successful
script run proves that the script accepted the call; it does not prove device
delivery. Inspect the script trace and the target devices.

## Offline payload checks

The repository includes a local Home Assistant template runner that checks
`notify_devices.yaml` against representative payload and validation cases. It
does not connect to Home Assistant or send notifications.

Install the locked Python environment with the test and lint tools:

```powershell
uv sync --locked --group lint --group test
uv run --locked python tools/check_notification_payloads.py (Get-ChildItem tools/notification-cases/*.yaml).FullName
```

Run the formatting and lint checks used by CI:

```powershell
uv run --locked --group lint black --check tools
uv run --locked --group lint pylint tools
uv run --locked --group lint pyright
```

Run the complete Python test suite:

```powershell
uv run --locked pytest
```

The GitHub Actions validation workflow runs these checks and the offline
payload cases on pull requests targeting `dev` or `main`, pushes to those
branches, and version-tag pushes.

The YAML case format has one entry per test:

```yaml
- name: Example payload
  variables:
    notify_message: Test notification
    data_tag: test-tag
  expected_payload:
    message: Test notification
    data:
      tag: test-tag
```

Use `expected_errors` for invalid input instead of `expected_payload`. Failed
case expectations and malformed files are reported with the file and case name
and cause a non-zero exit status.

Offline checks cover payload shape and input guards. They do not verify that
the Companion App displays or interprets an option correctly.

## Live-device testing

The copy-ready action examples are grouped under
[`tests/live-environment/`](./tests/live-environment/README.md). Each suite
names the test script, supported platforms, target devices, numbered cases,
and expected trace/payload behavior.

Before a live run:

1. Use the blueprint branch under test to create a separate test script.
2. Replace device-ID placeholders with explicit test device IDs.
3. Record the Home Assistant Core, Home Assistant Companion App, and device OS
   versions.
4. Disable or remove notifications that could leave a stale tag or Live
   Activity behind before starting a tagged sequence.

Run one YAML example at a time in **Developer Tools → Actions** or with the
saved test script. Open the script trace after every call and verify both the
platform-filtered payload and the device result. Record pass, fail, or
untested for each numbered case. If a suite includes invalid-input cases,
confirm that the validation branch stops the script before delivery.
