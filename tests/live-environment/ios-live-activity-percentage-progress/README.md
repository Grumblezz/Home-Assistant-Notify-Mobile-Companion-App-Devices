# iOS Live Activity percentage progress

## Purpose

Check iOS Live Activity percentage progress, completion, and ordinary
notification filtering.

## Requirements

- An iOS test device running iOS 17.2 or later.
- Home Assistant Companion App and Core versions that support Live Activities.
- Replace `REPLACE_WITH_IOS_DEVICE_ID` with an explicitly selected test ID.

## Safety and setup

Run these cases only on a configured iOS test device running iOS 17.2 or later
with a Home Assistant Companion App and Core version that support Live Activities.

Use the script call exactly as shown, and replace
`REPLACE_WITH_IOS_DEVICE_ID` in the selected test automation with an explicitly
selected iOS test device ID. Do not run it with the unresolved placeholder.

## Test cases

| Case | YAML example | Expected behavior |
| --- | --- | --- |
| Start and update | [01-start-and-update.yaml](01-start-and-update.yaml) | An iOS Live Activity starts and updates with 50% progress. |
| Complete | [02-complete.yaml](02-complete.yaml) | The activity reaches 100% progress. |
| Ordinary notification | [03-ordinary-notification.yaml](03-ordinary-notification.yaml) | An ordinary notification is delivered without Live Activity progress fields. |

## Cleanup

Clear the Live Activity created by the start/update case and dismiss any
remaining test notification.
