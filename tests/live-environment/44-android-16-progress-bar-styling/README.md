# Issue #44: Android 16 progress bar styling

## Purpose

Validate Android 16 progress-bar styling, editor configuration, platform
filtering, input validation, and Live Update behavior.

## Requirements

- An isolated Home Assistant test instance with the branch blueprint.
- Android 16+ for styled progress; optional iOS device for filtering checks.
- Android 16+ and Live Updates enabled for the Live Update checks.
- Record Core, OS, and Companion App versions used.

## Safety and setup

Use a test Home Assistant instance where `script.notify_mobile_app_devices` is based on
the blueprint under test. Paste one file at a time into **Developer Tools >
Actions > YAML mode**. Keep the action unchanged and replace
`REPLACE_WITH_ANDROID_DEVICE_ID` and `REPLACE_WITH_IOS_DEVICE_ID` with explicit
test device IDs. If a platform is unavailable, omit only its device ID and mark
it untested. Never omit `notify_devices` or leave it empty, and do not run
cases with unresolved placeholders.

## Test cases

| Case                            | YAML example                                                                   | Expected behavior                                                                                                                     |
| ------------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------- |
| 01 - Start at 0%                | [`01-start-styled-progress.yaml`](01-start-styled-progress.yaml)               | Android shows two segments, a milestone at 20, and start, end, and tracker icons. The trace has `progress: 0` and `progress_max: 60`. |
| 02 - Advance to 75%             | [`02-update-styled-progress.yaml`](02-update-styled-progress.yaml)             | The same notification advances to 45 of 60 units. The trace has `progress: 45`, `progress_max: 60`, and the same styling.             |
| 03 - Complete at 100%           | [`03-complete-styled-progress.yaml`](03-complete-styled-progress.yaml)         | The same bar fills completely; the trace has `progress: 60` and `progress_max: 60`.                                                   |
| 04 - Remove the bar             | [`04-remove-progress.yaml`](04-remove-progress.yaml)                           | The trace has `progress: -1` without other progress keys. The bar disappears and the notification stays visible.                      |
| 05 - Reject progress above 100% | [`05-reject-out-of-range-progress.yaml`](05-reject-out-of-range-progress.yaml) | Validation rejects percentage 101 before any notify action.                                                                           |
| 06 - Reject conflicting modes   | [`06-reject-conflicting-progress.yaml`](06-reject-conflicting-progress.yaml)   | Validation rejects styled progress combined with indeterminate mode before any notify action.                                         |

### Run notes

Run cases 01-04 in order with the same targets and tag, waiting for each
change to appear. Then run cases 05-06.

On iOS, 01 through 04 should produce standard notifications with the same
tag and no Android progress or styling keys in the trace.

### Visual editor check

To check the progress styling selector, also build case 01 in the visual
action editor. Add both segment rows and the milestone row, choose MDI icons,
enter the hex colors, and compare the generated YAML and trace with case 01.

### Android Live Update

Enable Live Updates for the Companion App and channel. Repeat 01 through 04
with only the Android 16+ test device, set `data_tag: issue-44-styled-live`,
and add `data_live_update: true` under `data` in every call. Record whether the
notification is promoted and how it renders. A correct trace alone does not
confirm either behavior.

### Older Android and video attachments

- **Older Android:** Run 02 against only the older device with a fresh tag.
  Check for an unstyled 75% bar. With the same tag, remove only the
  `data_progress_style` block, keep `data_progress: 75`, and compare.
- **Optional video check:** On Android 16+, use case 02 with a fresh tag and
  set `data_camera` to a known playable video URL or media path. Compare with
  the same action without the styled progress block. The app should not show
  the video when styling is active.

## Cleanup

Remove test notifications and any remaining Live Update after the cases.
