# Issue #50: Image entities and iOS attachment options

## Purpose

Validate image-entity and camera payloads, iOS attachment options, Nest media
regressions, and attachment-input validation.

## Requirements

- Home Assistant Core 2026.7.0 editor and a test script created from the branch
  blueprint.
- Test image and camera entities; a compatible Nest camera is optional.
- Explicit Android and iOS test devices for delivery checks.
- Use non-sensitive media and record Core, OS, and Companion App versions.

## Safety and setup

Use a test script named `Notify Devices` (`script.notify_mobile_app_devices`) created
from the branch blueprint. Do not replace the production blueprint or script.
In an isolated Home Assistant 2026.7.0 editor, create a call with the **Camera
or image entity** picker and **iOS attachment options**. Verify both entity
domains are available. Save and reopen the call, then verify that the selected
entity and the attachment mapping round-trip. Check that unselected options
are omitted and that an explicitly set `false` remains a Boolean.

For delivery checks, replace `REPLACE_WITH_ANDROID_DEVICE_ID` and
`REPLACE_WITH_IOS_DEVICE_ID` with explicitly selected test devices. Replace
other placeholders with a test entity or media path. Use non-sensitive media.
## Test cases

| Case                   | YAML example                                         | Expected behavior                                                                                                                                                                                       |
| ---------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01 - Image entity      | [`01-image-entity.yaml`](01-image-entity.yaml)       | Both devices get `image: /api/image_proxy/<image_entity_id>` and display the still image. Neither gets a camera `entity_id` or attachment mapping.                                                      |
| 02 - iOS override      | [`02-ios-override.yaml`](02-ios-override.yaml)       | Android uses the image entity; iOS uses the distinct override image and receives the nested attachment options. Verify lazy loading if observable; otherwise note it as unverified.                     |
| 03 - Camera regression | [`03-camera.yaml`](03-camera.yaml)                   | Android gets the camera proxy snapshot; iOS gets the camera `entity_id` and hides its thumbnail. Verify MJPEG expansion when supported and repeat without attachment options for the default thumbnail. |
| 04 - Nest regression   | [`04-nest.yaml`](04-nest.yaml)                       | Preserve the thumbnail `image` and companion `video` payloads from a valid Nest event path. Skip if no compatible Nest camera is available.                                                             |
| 05 - Invalid options   | [`05-invalid-options.yaml`](05-invalid-options.yaml) | Attachment validation fails before either phone receives a notification.                                                                                                                                |

### Run notes

Run one case at a time from **Developer Tools > Actions > YAML mode** and
inspect the final notify payloads in the script trace. Keep `notify_devices`
explicit and nonempty, and do not run cases with unresolved placeholders.

## Cleanup

Dismiss the test notifications and remove temporary media or test entities
created solely for this suite.
