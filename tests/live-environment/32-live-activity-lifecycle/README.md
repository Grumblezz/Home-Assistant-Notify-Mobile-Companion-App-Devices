# Issue #32: Live Activity lifecycle and progress regression tests

## Purpose

Verify Live Activity and Live Update payloads, validation, progress behavior,
and clearing without changing existing normal notifications.

## Requirements

- An isolated Home Assistant test script built from the feature blueprint.
- Explicit Android and iOS Mobile App device IDs for the platform cases.
- Record the Home Assistant Core, OS, and Companion App versions used.

## Safety and setup

These YAML files are manual action examples, not scripts to import. Create an
isolated test script from the feature blueprint; do not overwrite a production
script. Copy one case at a time into **Developer Tools > Actions > YAML mode**.
Replace the Android and iOS device placeholders with explicitly selected
Mobile App device IDs. Keep `notify_devices` explicit and nonempty, and do not
run cases with unresolved placeholders. Inspect the script trace after each
run and record the Core, OS, and Companion App versions.

## Test cases

| Case | YAML example | Expected behavior |
| --- | --- | --- |
| 01 - Normal message | [`01-normal-message.yaml`](01-normal-message.yaml) | Sends a regular notification without Live Activity fields. |
| 02 - Normal message without tag | [`02-normal-message-without-tag.yaml`](02-normal-message-without-tag.yaml) | Verifies the normal-message path when no tag is supplied. |
| 09 - Missing message | [`09-missing-notify-message.yaml`](09-missing-notify-message.yaml) | Confirms the existing missing-message fallback behavior. |
| 03 - Live Update start | [`03-live-update-start.yaml`](03-live-update-start.yaml) | Starts a Live Update using a valid tag. |
| 04 - Live Update update | [`04-live-update-update.yaml`](04-live-update-update.yaml) | Replaces or updates the same Live Update. |
| 05 - Live Update false | [`05-live-update-false-normal.yaml`](05-live-update-false-normal.yaml) | Sends a normal notification with `live_update: false`. |
| 06 - Live Update false with other fields | [`06-live-update-false-with-other-fields.yaml`](06-live-update-false-with-other-fields.yaml) | Confirms false does not alter other notification fields. |
| 07 - Existing clear control | [`07-existing-clear-control.yaml`](07-existing-clear-control.yaml) | After a matching update arrives, clears it using the existing control. |
| 08 - Existing clear Boolean | [`08-existing-clear-boolean.yaml`](08-existing-clear-boolean.yaml) | Clears a matching update or notification using the Boolean clear input. |
| 10 - Missing tag | [`10-live-update-missing-tag.yaml`](10-live-update-missing-tag.yaml) | Rejects a Live Update without a tag before delivery. |
| 11 - Invalid tag | [`11-live-update-invalid-tag.yaml`](11-live-update-invalid-tag.yaml) | Rejects an invalid Live Update tag before delivery. |
| 12 - Invalid Boolean | [`12-live-update-invalid-boolean.yaml`](12-live-update-invalid-boolean.yaml) | Rejects an invalid Live Update Boolean before delivery. |
| 13 - Missing Android title | [`13-live-update-missing-android-title.yaml`](13-live-update-missing-android-title.yaml) | Stops before delivery when the Android Live Update title is missing. |
| 14 - Progress with Live Update | [`14-progress-with-live-update.yaml`](14-progress-with-live-update.yaml) | Verifies progress behavior on the Live Update path. |
| 15 - Progress on normal message | [`15-progress-normal-message.yaml`](15-progress-normal-message.yaml) | Verifies normal progress behavior without a Live Update. |
| 16 - Remove progress | [`16-progress-remove.yaml`](16-progress-remove.yaml) | Removes progress while preserving the notification behavior. |

Run the cases in table order. For case 07, start case 03 and wait for delivery
before clearing. Run case 08 only while a matching activity or notification
exists; create one first if case 07 has already cleared it.

### Pass criteria

- Normal messages still send without `data_live_update`.
- A missing `notify_message` does not silently change normal calls.
- Live updates start and update only with matching valid tags.
- `data_live_update: false` sends a normal notification payload containing
  `live_update: false` and does not require special clearing behavior.
- False does not alter `notify_message` or clear the notification.
- Clear and live-update false paths do not conflict.
- Invalid Boolean, tag, and missing-title cases stop before delivery.
- Progress behavior remains unchanged by the live-update fields.

## Cleanup

Run the matching clear case for any active test notification or Live Activity.
Before repeating the start case, make sure the prior activity is gone.
