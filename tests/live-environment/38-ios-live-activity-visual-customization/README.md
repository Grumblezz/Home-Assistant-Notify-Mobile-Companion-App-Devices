# Issue #38: iOS Live Activity visual customization

## Purpose

Validate iOS Live Activity styling, progress direction, relevance ordering,
platform filtering, and clear behavior.

## Requirements

- Home Assistant Core 2026.7.0 or later.
- iPhone on iOS 17.2 or later with Live Activities enabled and Companion App
  token sync working.
- Android 16 or later for mixed-device Live Update checks.
- Dynamic Island and relevance checks depend on device and app support.

## Safety and setup

Create an isolated test script from the feature blueprint using a separate
blueprint path and script entity. Do not overwrite your production script.
The examples use `script.notify_mobile_app_devices_issue_38`; replace it if needed.

Copy one YAML file at a time into **Developer Tools > Actions > YAML mode**.
Replace `REPLACE_WITH_ANDROID_DEVICE_ID` and `REPLACE_WITH_IOS_DEVICE_ID` with
the IDs of your chosen Mobile App devices. Keep `notify_devices` as an explicit,
nonempty list in every call; omitting it can broadcast. Do not run cases with
unresolved placeholders. If you have no Android test device, remove only the
Android entry and treat platform filtering as untested on a real device.

## Test cases

| Case                             | YAML example                                                     | Expected behavior                                                                                                                                              |
| -------------------------------- | ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 - Styled countdown            | [`01-styled-countdown.yaml`](01-styled-countdown.yaml)           | iOS gets all five styling keys with numeric score `0.5`; Android gets none. Check the dark background, white text, and green countdown bar on the Lock Screen. |
| 02 - Decreasing update           | [`02-decreasing-update.yaml`](02-decreasing-update.yaml)         | The same tag updates in place; the bar drains, and the iOS trace shows `decreasing` and numeric zero. Android gets no styling keys.                            |
| 03 - Default direction           | [`03-default-direction.yaml`](03-default-direction.yaml)         | The iOS trace omits the three color keys and direction key; the bar drains by default. The washer score returns to `0.5`.                                      |
| 04 - Second activity             | [`04-second-activity.yaml`](04-second-activity.yaml)             | If beta scoring is supported, the kitchen timer starts at `0.2`, below the washer at `0.5`. Check priority on the Lock Screen and supported Dynamic Island.    |
| 05 - Raise priority              | [`05-raise-priority.yaml`](05-raise-priority.yaml)               | The kitchen timer updates in place at `1` and takes priority. Skip cases 04-05 if beta relevance scoring is unavailable.                                       |
| 06 - Ordinary notification       | [`06-ordinary-notification.yaml`](06-ordinary-notification.yaml) | Both devices receive an ordinary notification without any of the five styling keys.                                                                            |
| 07 - Invalid input               | [`07-invalid-input.yaml`](07-invalid-input.yaml)                 | Rejects an invalid direction before delivery. Then test score `1.1` and expect a relevance-score validation error.                                             |
| 08 - Clear washer                | [`08-clear.yaml`](08-clear.yaml)                                 | Clears the washer activity using its original tag without styling keys.                                                                                        |
| 09 - Clear kitchen               | [`09-clear-kitchen.yaml`](09-clear-kitchen.yaml)                 | Clears the kitchen activity created for the ordering test.                                                                                                     |
| 10 - Clear ordinary notification | [`10-clear-ordinary.yaml`](10-clear-ordinary.yaml)               | Dismisses the ordinary test notification on both devices.                                                                                                      |

### Run notes

Run the cases in table order. Let the bar move before updating and allow each
update to arrive. Repeating the relative duration starts the countdown from
five minutes again; compare the bar movement, not the deadline between calls.
After each run, inspect the nested `data` on each notify action in the test
script's **Traces**.

### Color picker check

The color examples use the same `[red, green, blue]` lists that the picker
provides. To test the picker itself, repeat case 01 in the Actions UI. If it
offers hex entry, enter `#101820`; the script input should be `[16, 24, 32]`,
and the iOS notify payload should contain `background_color: "#101820"`.

## Cleanup

Each clear command matches only one tag on the selected devices. Run 08, 09,
and 10 separately to clean up everything created by this suite. Before
repeating 01, make sure the previous washer activity is gone so you're testing
a fresh start.
