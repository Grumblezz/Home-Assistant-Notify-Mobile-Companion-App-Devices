# Issue #42: Android indeterminate progress

## Purpose

Check Android indeterminate progress, percentage transitions, removal,
validation, and Live Update behavior, including iOS filtering.

## Requirements

- Home Assistant Core 2026.7.0 or later.
- Android device for progress checks; Android 16+ for Live Updates.
- Optional iOS test device for platform-filtering checks.
- Record Core, OS, and Companion App versions used.

## Safety and setup

Create an isolated script from the feature blueprint on Home Assistant Core
2026.7.0 or later. The examples use `script.notify_mobile_app_devices_issue_42`; replace
it if your test script has another name. Do not overwrite a production script.

Paste one action at a time into **Developer Tools > Actions > YAML mode**.
Replace `REPLACE_WITH_ANDROID_DEVICE_ID` and `REPLACE_WITH_IOS_DEVICE_ID` with
explicit Mobile App test device IDs. Remove the iOS entry if no iPhone is
available and mark iOS filtering as not tested on a device. Never omit
`notify_devices` or leave it empty, and do not run cases with unresolved
placeholders.

## Test cases

| Case                          | YAML example                                                   | Expected behavior                                                                                                                    |
| ----------------------------- | -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| 01 - Start indeterminate      | [`01-start-indeterminate.yaml`](01-start-indeterminate.yaml)   | Android gets `progress: 0` and `progress_indeterminate: true` without `progress_max`; the bar animates without a percentage.         |
| 02 - Switch to 50%            | [`02-update-percentage.yaml`](02-update-percentage.yaml)       | Android gets `progress: 50` and `progress_max: 100` without `progress_indeterminate`; the same notification shows a half-filled bar. |
| 03 - Remove the bar           | [`03-remove-progress.yaml`](03-remove-progress.yaml)           | Android gets `progress: -1` without other progress keys; the bar disappears and the completion notification remains.                 |
| 04 - Reject conflicting modes | [`04-conflicting-progress.yaml`](04-conflicting-progress.yaml) | Rejects `data_progress_indeterminate` combined with `data_progress` or `data_progress_remove` before any notify action.              |

### Run notes

Run cases 01-03 in table order, waiting for each step before sending the next.
Keep the same targets and `data_tag` throughout. Inspect the nested `data` for
each `notify.mobile_app_*` action in the script trace.

On iOS, each of 01 through 03 should appear as a normal notification or update
without a progress bar. Its trace should keep the tag and omit `progress`,
`progress_max`, and `progress_indeterminate`.

### Android Live Update variation

On Android 16 or later, with Live Updates allowed for the Companion App and
notification channel, repeat 01 through 03 with these changes in every action:

- Keep only the Android test device in `notify_devices`.
- Change `data_tag` to `issue-42-progress-live` and add `data_live_update: true`
  under `data`. Keep the supplied title.

The Android trace should have the same progress fields as the standard run,
plus `live_update: true` and the new tag. Check whether the app promotes the
notification to a Live Update and record how each step renders compared with
the standard notification. A correct trace alone does not establish that a
Live Update was promoted or that its bar animated.

## Cleanup

Dismiss the test notifications after the cases. Clear the Live Update if it
remains active.
