# Issue #40: Cross-platform notification icons

## Purpose

Check Android and iOS notification icon handling, image precedence, Live
Activity filtering, same-tag updates, and clear behavior.

## Requirements

- Home Assistant Core 2026.7.0 or later.
- iOS 17.2+ with Live Activities and Companion App token sync for cases 05-06.
- Android 16+ for Live Update cases.
- Two different reachable images for cases 03-04.
- Record Core, OS, and Companion App versions used.

## Safety and setup

Create an isolated script from the feature blueprint. The examples use
`script.notify_mobile_app_devices_issue_40`; replace it if your test script has another
name. Do not overwrite a production script.

Copy one YAML file at a time into **Developer Tools > Actions > YAML mode**.
Replace `REPLACE_WITH_ANDROID_DEVICE_ID` and `REPLACE_WITH_IOS_DEVICE_ID` with
explicit Mobile App test device IDs. If you have only one test device, remove
the other entry, but never omit `notify_devices` or leave it empty. Do not run
cases with unresolved placeholders. Replace the image paths in 03 and 04 with
two **different** images the phones can fetch. For the supplied
`/local/` paths, these are files under `www/icons/` and `www/images/` in the
Home Assistant config directory. A reachable HTTPS image URL also works.

## Test cases

| Case                          | YAML example                                                           | Expected behavior                                                                                                                                                                                       |
| ----------------------------- | ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 - Android baseline         | [`01-standard-baseline.yaml`](01-standard-baseline.yaml)               | Android receives `notification_icon: mdi:washing-machine` and `color: "#03a9f4"`. iOS gets no icon keys.                                                                                                |
| 02 - iOS MDI sender           | [`02-ios-mdi-sender.yaml`](02-ios-mdi-sender.yaml)                     | iOS uses the title as sender and an MDI avatar; Android gets its MDI icon and tint without `notification_icon_color`. Removing `notify_title` should still send a standard iOS alert without icon keys. |
| 03 - URL icon                 | [`03-url-icon.yaml`](03-url-icon.yaml)                                 | Android shows the URL icon and retains its MDI status-bar icon. iOS uses the URL as sender avatar and gets `icon_url` without the Android icon keys.                                                    |
| 04 - URL icon with attachment | [`04-url-icon-with-attachment.yaml`](04-url-icon-with-attachment.yaml) | Android receives both `icon_url` and `image`, with the attachment taking precedence. iOS gets the URL sender avatar and a separate attachment.                                                          |
| 05 - Live start               | [`05-live-start.yaml`](05-live-start.yaml)                             | iOS shows the gold washer glyph on a purple card; Android uses the MDI icon with `color` as its tint, not a card background.                                                                            |
| 06 - Same-tag update          | [`06-live-update.yaml`](06-live-update.yaml)                           | The same tag updates with a green MDI icon. iOS gets `notification_icon_color`; Android gets `color`. Neither live payload includes the supplied `icon_url`.                                            |
| 07 - Clear Live Activity      | [`07-clear-live.yaml`](07-clear-live.yaml)                             | Sends `clear_notification` using the exact live tag and no icon fields.                                                                                                                                 |
| 08 - Clear standard alert     | [`08-clear-standard.yaml`](08-clear-standard.yaml)                     | Clears the standard test tag. Dismiss any earlier alert that remains.                                                                                                                                   |

### Run notes

After each case, inspect the nested `data` for each notify action in the script
trace and check the phone; the trace shows what was sent, not what the
Companion App rendered. Run case 05 before 06 and allow the start to arrive
before updating.

### Android 17 compatibility note

On Android 17, check the installed Companion App version before judging icon
rendering. The Android 17 rendering fix is included in `2026.12.1` and
`2026.12.2` ([upstream fix](https://github.com/home-assistant/android/pull/8019)).

### Payload notes

The tint in cases 05 and 06 applies to the MDI glyph, not a downloaded PNG. The
PNG in cases 03 and 04 is a separate option for standard notifications and
keeps its original colors.

## Cleanup

Run cases 07 and 08 separately because each clear targets one tag.
