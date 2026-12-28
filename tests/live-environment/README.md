# Live environment test suites

These are manual action examples, not scripts to import. Create an isolated
test script and run one YAML case at a time from **Developer Tools > Actions >
YAML mode**. Replace `REPLACE_WITH_ANDROID_DEVICE_ID` and
`REPLACE_WITH_IOS_DEVICE_ID` with explicitly selected Mobile App device IDs.
Keep `notify_devices` explicit and nonempty; do not run a case with unresolved
placeholders. Issue #59 person-only and empty-selection cases intentionally
test `notify_people` without direct device targets.

| Issue                      | Test suite                                                                                              |
| -------------------------- | ------------------------------------------------------------------------------------------------------- |
| #32                        | [Live Activity lifecycle and Android progress regression](./32-live-activity-lifecycle/README.md)       |
| #34                        | [Live timer parity](./34-timer-parity/README.md)                                                        |
| #36                        | [Status text and quiet updates](./36-status-text-quiet-updates/README.md)                               |
| #38                        | [iOS Live Activity visual customization](./38-ios-live-activity-visual-customization/README.md)         |
| #40                        | [Cross-platform notification icons](./40-cross-platform-notification-icon-options/README.md)            |
| #42                        | [Android indeterminate progress](./42-android-indeterminate-progress/README.md)                         |
| #44                        | [Android 16 progress styling](./44-android-16-progress-bar-styling/README.md)                           |
| #46                        | [Android notification channel customization](./46-android-notification-channel-customization/README.md) |
| #48                        | [Structured notification action editor](./48-structured-notification-action-editor/README.md)           |
| #50                        | [Attachment options and image entities](./50-attachment-options-and-image-entities/README.md)           |
| #51                        | [iOS notification-triggered Shortcuts](./51-ios-notification-triggered-shortcuts/README.md)             |
| #54                        | [Advanced raw notification payload](./54-advanced-raw-notification-payload/README.md)                   |
| #59                        | [Person-based notification targeting](./59-person-notification-targeting/README.md)                     |
| iOS Live Activity progress | [iOS Live Activity percentage progress](./ios-live-activity-percentage-progress/README.md)              |
