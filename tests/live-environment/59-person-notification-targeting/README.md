# Issue #59: Person-based notification targeting

## Purpose

Validate recipient expansion from Home Assistant people, deduplication,
exclusions, zone filtering, and home/away filtering.

## Requirements

- An isolated Home Assistant test instance with the branch blueprint.
- Test people with intentionally configured Mobile App device trackers.
- Android and iOS devices for direct-target and platform-filtering cases.

## Safety and setup

These YAML files are manual action examples, not scripts to import. Load the
branch blueprint separately and use an isolated test script. Run one case at a
time from **Developer Tools > Actions > YAML mode**. Replace uppercase
`REPLACE_WITH_*` device placeholders with explicitly selected test device
IDs, and use only the named test people. Cases 01 and 04 intentionally omit
`notify_devices` to test person-only and empty/stale selection behavior; do not
add direct targets to those cases or use them outside the isolated test setup.

### Isolated test instance

Load the exact branch version of `notify_devices.yaml` as a separate blueprint
under a different name. Create a throwaway script such as
`script.notify_mobile_app_devices_person_test`; do not replace the live production script.
Run the editor and trace checks first. No live notification should be sent during
an isolated editor-only check.

## Test cases

| Case                            | YAML example                                                           | Expected behavior                                                                                         |
| ------------------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| 01 - Person only                | [`01-person-only.yaml`](01-person-only.yaml)                           | The selected person's registered Mobile App devices receive the notification; other trackers are ignored. |
| 02 - Direct devices only        | [`02-direct-only.yaml`](02-direct-only.yaml)                           | Direct-device behavior is unchanged when `notify_people` is omitted.                                      |
| 03 - Mixed and deduplicated     | [`03-mixed-and-deduplicated.yaml`](03-mixed-and-deduplicated.yaml)     | Person-derived and direct devices are merged and deduplicated.                                            |
| 04 - Empty or stale selection   | [`04-empty-or-stale-selection.yaml`](04-empty-or-stale-selection.yaml) | Unknown people, people without Mobile App trackers, and stale trackers add no recipients or notify call.  |
| 05 - Exclusion                  | [`05-excluded-person-device.yaml`](05-excluded-person-device.yaml)     | An excluded direct or person-derived device is removed from the merged recipient list.                    |
| 06 - Zone and home/away filters | [`06-zone-and-home-away.yaml`](06-zone-and-home-away.yaml)             | Zone inclusion is intersected with the merged list before Home/Away or Prefer Home filtering.             |

### Target setup notes

Replace placeholders with explicitly selected test devices and people. Do not
broadcast. For case 03, configure the person to include the device represented
by `REPLACE_WITH_DEVICE_ALSO_ASSOCIATED_WITH_TEST_PERSON`; the trace should list
that device once. For case 05, make `REPLACE_WITH_DEVICE_TO_EXCLUDE` match a
selected direct or person-associated device.

### Editor and trace validation

1. Confirm the script editor shows `notify_people` as a repeatable person
   selector and `notify_devices` remains available for direct selection.
2. Save a person-only call, reopen it, and verify `notify_people` remains a list
   of `person.*` entities.
3. Save a mixed call and inspect the script trace or outgoing notify calls.
   Confirm duplicate device IDs occur once and no non-Mobile-App trackers are
   converted into devices.

### Physical-device checks

Use explicitly selected test devices. Check person-to-tracker associations,
unavailable/stale behavior, and whether Android-only and iOS-only payload fields
behave as expected.

## Cleanup

Clear test notifications from devices and remove temporary test people or
device-tracker associations when they are no longer needed.
