# Issue #54: Advanced raw notification payload

## Purpose

Check nested raw-payload round-tripping, platform-specific key filtering, and
iOS notification grouping.

## Requirements

- An isolated test script created from the branch blueprint.
- Explicit Android and iOS test devices to exercise both platform filters.
- Record iOS, Android, and Companion App versions used.

## Safety and setup

Replace `REPLACE_WITH_ANDROID_DEVICE_ID` and `REPLACE_WITH_IOS_DEVICE_ID` with
explicitly selected device IDs. Keep `notify_devices` explicit and nonempty; do
not broadcast or run this case with unresolved placeholders.

## Test cases

| Case | YAML example | Expected behavior |
| --- | --- | --- |
| 01 - Mixed platform | [`01-mixed-platform.yaml`](01-mixed-platform.yaml) | `data_raw_payload` round-trips without changing nested mappings. Android receives `android_custom_option` but no `thread-id`; iOS receives `thread-id: raw-payload-live-test` but no Android key. Both receive `custom_nested`. Repeating the same iOS thread ID should group or replace the notification. |

### Run notes

Run the case from **Developer Tools > Actions > YAML mode**, inspect the
script trace, then repeat it with the same iOS `thread-id`.

This is a payload/filtering check, not a guarantee that an arbitrary custom key
is recognized by the Companion App.

## Cleanup

Dismiss the test notifications from both devices after checking grouping.
