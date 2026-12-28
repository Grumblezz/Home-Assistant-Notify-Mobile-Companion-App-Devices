# Issue #46: Android notification channel customization

## Purpose

Check Android notification-channel customization, validation, defaults,
removal, and the visual editor.

## Requirements

- A test Home Assistant instance with the branch blueprint.
- An Android test device; an iOS device is optional for filtering checks.
- Use fresh channel names when a case requires a new channel.
- Record Core, OS, and Companion App versions used.

## Safety and setup

Use a test Home Assistant instance where `script.notify_mobile_app_devices` is based on
the branch blueprint. Do not replace the production script. Paste each YAML
file into **Developer Tools > Actions > YAML mode**. Keep the action unchanged
and replace `REPLACE_WITH_ANDROID_DEVICE_ID` and
`REPLACE_WITH_IOS_DEVICE_ID` under `notify_devices` with explicit test device
IDs. If you have no Apple test device, remove only the iOS entry and mark Apple
filtering untested. Do not run cases with unresolved placeholders.

## Test cases

| Case                                   | YAML example                                                                             | Expected behavior                                                                                                  |
| -------------------------------------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| 01 - Create a channel                  | [`01-create-channel.yaml`](01-create-channel.yaml)                                       | Android receives `vibrationPattern: "0, 250, 100, 250"` and `ledColor: "#2df56d"`; Apple receives neither key.     |
| 02 - Send different settings           | [`02-send-different-settings.yaml`](02-send-different-settings.yaml)                     | Android receives `"0, 1000"` and `"#ff0000"` in the trace, while the existing channel keeps its original defaults. |
| 03 - Remove the channel                | [`03-remove-channel.yaml`](03-remove-channel.yaml)                                       | Sends `remove_channel` without either customization key; the channel disappears.                                   |
| 04 - Restore the channel               | [`04-restore-channel.yaml`](04-restore-channel.yaml)                                     | The channel reappears with its original defaults even though the trace sends case 02 values.                       |
| 05 - Reject missing channel            | [`05-reject-missing-channel.yaml`](05-reject-missing-channel.yaml)                       | Validation stops before either device receives a notification.                                                     |
| 06 - Reject fractional duration        | [`06-reject-fractional-duration.yaml`](06-reject-fractional-duration.yaml)               | Rejects the non-whole duration before any notify action.                                                           |
| 07 - Reject invalid RGB                | [`07-reject-invalid-rgb.yaml`](07-reject-invalid-rgb.yaml)                               | Rejects the out-of-range RGB component before any notify action.                                                   |
| 08 - Verify distinct vibration         | [`08-verify-distinct-vibration.yaml`](08-verify-distinct-vibration.yaml)                 | On a fresh channel, Android vibrates in eleven 250 ms pulses separated by 100 ms pauses.                           |
| 09 - Remove distinct vibration channel | [`09-remove-distinct-vibration-channel.yaml`](09-remove-distinct-vibration-channel.yaml) | Removes the channel from case 08. Removal does not reset defaults; use a fresh name to rerun case 08.              |

### Run notes

Run cases 01-04 in order on the same Android device and channel. For a rerun,
use a channel name never used on that device. Then run cases 05-08. Verify or
replace the device ID in case 08 before running, and use a fresh channel name
for each rerun. Run case 09 afterward with the same device and channel name.

### Visual editor check

Also build case 01 in the visual action editor: add four numeric duration rows
and choose a color in the RGB picker. Use another fresh channel name if you
run it. Record Core, Android, and Companion App versions and actual behavior.
Check the LED only on compatible hardware; otherwise mark it untested.

## Cleanup

After completing the checks, run case 03 to remove the test channel and case 09
to remove the distinct-vibration channel. Use the same device IDs and channel
names used to create them.
