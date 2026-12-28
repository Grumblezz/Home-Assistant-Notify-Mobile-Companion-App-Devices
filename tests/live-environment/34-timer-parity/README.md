# Issue #34: Live timer tests

## Purpose

Check countdown and absolute-time timer payload parity, ordinary notification
filtering, input validation, and timer clearing across iOS and Android.

## Requirements

- Home Assistant Core 2026.7.0 or later.
- iOS 17.2+ for Live Activities and Android 16+ for Live Updates.
- Record the Companion App, OS, and Core versions used.

## Safety and setup

These YAML files are manual action examples, not scripts to import. Create a
separate `script.notify_mobile_app_devices` from the feature blueprint; do not overwrite
your existing blueprint or production script. Run one case at a time from
**Developer Tools > Actions > YAML mode**. Replace both device placeholders
with explicitly selected Mobile App device IDs; remove only the unavailable
platform's entry. Keep `notify_devices` explicit and nonempty, and do not run
cases with unresolved placeholders. Open the isolated script's **Traces** to
inspect the nested `data` passed to each `notify.mobile_app_*` action.

## Test cases

| Case                                    | YAML example                                                     | Expected behavior                                                                                                                                                                                   |
| --------------------------------------- | ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 - Relative timer                     | [`01-relative-live.yaml`](01-relative-live.yaml)                 | Both devices receive numeric `when: 2700`, `chronometer: true`, and `when_relative: true`. The countdown advances without another update.                                                           |
| 02 - Absolute timer                     | [`02-absolute-live.yaml`](02-absolute-live.yaml)                 | Both receive `chronometer: true` and a Unix timestamp in `when` (number on iOS, existing string on Android), without `when_relative`. A future date counts down; use a past date to check count-up. |
| 03 - Ordinary notification              | [`03-ordinary-notification.yaml`](03-ordinary-notification.yaml) | Android keeps its existing timer and timestamp; iOS receives an ordinary message without the timer keys.                                                                                            |
| 04 - Invalid duration                   | [`04-invalid-duration.yaml`](04-invalid-duration.yaml)           | Stops with an invalid-duration error before any notify action. Repeat with `0`, `-1`, `true`, and `"invalid"` if desired.                                                                           |
| 05 - Conflicting inputs                 | [`05-conflicting-inputs.yaml`](05-conflicting-inputs.yaml)       | Stops with a mutually exclusive input error before any notify action.                                                                                                                               |
| 06 - Relative timer without Live Update | [`06-relative-without-live.yaml`](06-relative-without-live.yaml) | Stops because the relative timer requires `data_live_update: true`; no notification is sent.                                                                                                        |
| 07 - Clear timer                        | [`07-clear-timer.yaml`](07-clear-timer.yaml)                     | Clears the activity from case 01 or 02 using the same tag. The clear command has no timer keys.                                                                                                     |

Cases 01 and 02 reuse the same tag and title. Give each update time to arrive;
avoid repeated pushes, especially on iOS. To switch between countdown and
count-up, use the same tag and inspect the new payload and device UI.

### Validation notes

For case 05, the trace should show **Validate timer** failing inside
**Validate notification inputs**, with no notification action reached. To
check simultaneous failures, add `data_progress: 101` to the same test.
Both **Validate timer** and **Validate progress** should show errors in the
trace, and neither device should receive a notification.

## Cleanup

Run case 07 to clear the activity created by cases 01 or 02. Dismiss any
ordinary test notification that remains before repeating the suite.
