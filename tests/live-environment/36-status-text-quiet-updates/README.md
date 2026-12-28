# Issue #36: Status text and quiet updates

## Purpose

Verify platform-specific quiet-update payloads, status text, timer behavior,
ordinary notifications, validation, and clearing.

## Requirements

- iOS/iPadOS 17.2+ with Live Activity token sync and Home Assistant Core 2026.7.0+.
- An Android 16+ device for Live Updates.
- Notifications enabled on both devices; check Focus, ringer, and Android
  channel settings before testing.
- Record the Core, OS, and Companion App versions used.

## Safety and setup

Create an isolated script from the feature branch blueprint, using a separate
blueprint path and script entity from production. The examples use
`script.notify_mobile_app_devices_issue_36`; replace it if your test script has a different
entity ID.

Copy one YAML file at a time into **Developer Tools > Actions > YAML mode**.
Replace `REPLACE_WITH_IOS_DEVICE_ID` and `REPLACE_WITH_ANDROID_DEVICE_ID` with
the IDs of your selected Mobile App devices. Keep `notify_devices` as a nonempty
explicit list; omitting the field can broadcast. Use the same devices in every
case. Do not run cases with unresolved placeholders or import these files as
scripts.

## Test cases

| Case                         | YAML example                                                         | Expected behavior                                                                                                                                                                                                                                                       |
| ---------------------------- | -------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 - Start                   | [`01-start.yaml`](01-start.yaml)                                     | Both payloads contain `critical_text: Washing` and neither quiet key. A new activity appears on each device and can alert normally. Compare the main message with the separate status text; check the Lock Screen/Dynamic Island on iOS and status-bar chip on Android. |
| 02 - Quiet update            | [`02-quiet-update.yaml`](02-quiet-update.yaml)                       | Both payloads contain `critical_text: Rinsing`. iOS gets `silent: true`, not `alert_once`; Android gets `alert_once: true`, not `silent`. The activity updates without repeating the alert.                                                                             |
| 03 - Quiet update with timer | [`03-quiet-update-with-timer.yaml`](03-quiet-update-with-timer.yaml) | Both payloads retain `critical_text`. Android shows an advancing countdown in the status-bar chip.                                                                                                                                                                      |
| 04 - Ordinary notification   | [`04-ordinary-notification.yaml`](04-ordinary-notification.yaml)     | A separate tag is used. Neither payload contains `critical_text` or `silent`; Android receives `alert_once: true`, while iOS does not.                                                                                                                                  |
| 05 - Invalid input           | [`05-invalid-input.yaml`](05-invalid-input.yaml)                     | Validation stops with `data_silent must be a boolean.` No notify action runs. For the second check, use `data_silent: true` and unquoted `data_critical_text: 123`; expect a string validation error.                                                                   |
| 06 - Clear                   | [`06-clear.yaml`](06-clear.yaml)                                     | Sends `message: clear_notification` with the original test tag and neither new key. The activity disappears on both devices.                                                                                                                                            |

### Run notes

Run the cases in table order. After each run, open the test script's **Traces**
and inspect the nested `data` on each `notify.mobile_app_*` action. Allow time
for updates to arrive; iOS may delay or batch quiet updates, so do not resend
rapidly.

## Cleanup

Clear any leftover ordinary test notification from case 04 manually. Before
repeating case 01, ensure the activity with tag `status-quiet-36` is gone so
you are testing a fresh start rather than an update.
