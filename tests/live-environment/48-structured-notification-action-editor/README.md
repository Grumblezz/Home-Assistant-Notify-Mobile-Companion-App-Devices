# Issue #48: Structured notification action editor

## Purpose

Verify that structured notification actions and Android progress styles round
trip through the Home Assistant visual editor without losing YAML data.

## Requirements

- Home Assistant 2026.7.0 editor and a fresh isolated test instance.
- A throwaway script created from the branch blueprint.
- Android and iOS test devices for delivery checks; no phone is needed for the
  editor-only round-trip.

## Safety and setup

These YAML files are manual action examples, not scripts to import. Use an
isolated test script and replace `REPLACE_WITH_ANDROID_DEVICE_ID` and
`REPLACE_WITH_IOS_DEVICE_ID` with explicitly selected test device IDs before
delivery checks. Keep `notify_devices` explicit and nonempty; do not run cases
with unresolved placeholders. The editor-only round-trip case must not be run.

## Test cases

| Case                                      | YAML example                                     | Expected behavior                                                                                                                                                                                                            |
| ----------------------------------------- | ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Editor round-trip                         | [`01-mixed-actions.yaml`](01-mixed-actions.yaml) | The visual editor preserves ordered actions, button titles, nested `x_test_metadata`, and YAML-only progress-style mappings. Do not execute this editor-only check.                                                          |
| 01 - Shared and platform-specific actions | [`01-mixed-actions.yaml`](01-mixed-actions.yaml) | Android gets **Open dashboard**, **Acknowledge**, and **Android notification history**; iOS gets **Open dashboard**, **Acknowledge**, and **Open iOS web page**. Check paths and the `mobile_app_notification_action` event. |
| 02 - Reply action                         | [`02-reply-action.yaml`](02-reply-action.yaml)   | Both platforms prompt for text and report `reply_text`; iOS uses the supplied placeholder, submit title, and supported SF Symbols icon.                                                                                      |
| 03 - No actions                           | [`03-no-actions.yaml`](03-no-actions.yaml)       | Neither payload includes `actions`. Repeating with `data_actions: []` has the same result.                                                                                                                                   |

### Editor-only procedure

Use a fresh test instance with the branch blueprint and a throwaway script
named `Notify Devices` (`script.notify_mobile_app_devices`). Do not replace the production
blueprint or script. Create a second throwaway script and add case 01 to its
sequence in YAML mode. If the editor flags the placeholder IDs, remove
`notify_devices` for this save-only check.

1. Enable **Custom Actions** if needed. Confirm button titles are used as
   labels, then edit the **Acknowledge** title and drag it above
   **Open dashboard**.
2. Save and reopen the script. Confirm `data_actions` remains an ordered list
   and `x_test_metadata` is unchanged. Edit its value in YAML mode, then verify
   it persists after saving and reopening.
3. In a separate copy, add a row. Check that **Action ID** and **Button title**
   are required, whether a blank row can be saved, and whether unset optional
   fields are omitted. Remove all rows and verify the field can be omitted.
4. Add one Android progress segment and milestone. Confirm
   `data_progress_style` remains a mapping and its child options remain lists.

If data is lost or advanced keys cannot be edited through YAML mode, do not
ship the selector replacement.

### Delivery notes

Replace the placeholders with Android and iOS test IDs. Do not broadcast. Run
cases 01-03 from **Developer Tools > Actions > YAML mode**, repeat case 01 with
the form-created actions, and compare the ordered action lists in the final
notify traces.

## Cleanup

Remove the throwaway scripts and dismiss any notifications created during the
delivery checks after preserving any trace information needed for the issue.
