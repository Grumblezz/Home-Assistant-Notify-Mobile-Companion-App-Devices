# Issue #51: iOS notification-triggered Shortcut live tests

## Purpose

Verify notification-triggered Shortcuts, result handling, and iOS-specific
payload filtering.

## Requirements

- An iPhone with the Home Assistant Companion App and an installed Shortcut
  named exactly `Evening routine` (or update each case to the chosen name).
- Record the iOS and Companion App versions used.

## Safety and setup

These YAML files are manual action examples, not scripts to import. Create an
isolated test script and run one case at a time from **Developer Tools >
Actions > YAML mode**. Replace `REPLACE_WITH_IOS_DEVICE_ID` in the iOS-only
cases with an explicitly selected iPhone device ID. Case 03 also targets
`REPLACE_WITH_ANDROID_DEVICE_ID` to check cross-platform filtering. Keep
`notify_devices` explicit and nonempty; do not run cases with unresolved
placeholders.

## Test cases

| Case | YAML example | Expected behavior |
| --- | --- | --- |
| 01 - Shortcut | [`01-shortcut.yaml`](01-shortcut.yaml) | Tapping the notification launches the named Shortcut with string inputs. Normal completion returns to Home Assistant and fires `ios.shortcut_run`. |
| 02 - Ignore result | [`02-ignore-result.yaml`](02-ignore-result.yaml) | `ignore_result: ignore` launches the Shortcut without reopening Home Assistant or firing `ios.shortcut_run`. |
| 03 - Mixed platform | [`03-mixed-platform.yaml`](03-mixed-platform.yaml) | Android payloads remain unchanged and do not gain `shortcut`. |
| 04 - Excluded modes | [`04-excluded-modes.yaml`](04-excluded-modes.yaml) | A clear call does not add `shortcut`. |
| 05 - Live Update | [`05-live-update.yaml`](05-live-update.yaml) | A Live Update call does not add `shortcut`. |

### Execution notes

The notification does not create a Shortcut; the exact name must already be
installed. Set the `name` field in each case if using a differently named
Shortcut. An opened Shortcuts app without execution usually means the requested
name does not match. iOS localization such as Dutch `Opdrachten` changes the
app label, not the Shortcut name. Verify event status and whether the app
reopened for cancel and failure outcomes.

## Cleanup

Dismiss the test notifications. Keep the Shortcut if it is a reusable test
fixture; otherwise remove it from the test device.
