# Frequently asked questions

These answers describe the current blueprint and repository behavior. App and
operating-system support can change, so check the
[Home Assistant Companion App notification documentation](https://companion.home-assistant.io/docs/notifications/)
for the installed app version.

## How do I import the blueprint and create the script?

Use the blueprint import link near the top of the
[README](./README.md), confirm the imported blueprint URL, and create a script
from **Settings -> Automations & scenes -> Scripts -> Add script -> Blueprint**.

[![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FGrumblezz%2FHome-Assistant-Notify-Mobile-Companion-App-Devices%2Fblob%2Fmain%2Fnotify_devices.yaml)

**1. Import the blueprint**

![Import the notification blueprint from GitHub](./docs/images/import-blueprint.png)

**2. Create a script from the imported blueprint**

![Create a script from the Notify Mobile App Devices blueprint](./docs/images/create-script-from-blueprint.png)

**3. Configure and save the script**

![Configure the notification script fields and save it](./docs/images/configure-and-save-script.png)

**4. Name the script**

![Rename the notification script](./docs/images/rename-script.png)

The script usually appears as `script.notify_mobile_app_devices`.

### Updating an imported blueprint

After updating the blueprint, re-import the GitHub URL from the blueprints
page:

**1. Open the blueprint menu**

Select **Re-import blueprint** from the menu in the row for **Notify Mobile App
Devices**.

![Re-import the Notify Mobile App Devices blueprint](./docs/images/re-import-blueprint.png)

**2. Confirm the re-import**

Home Assistant warns that re-importing overwrites the existing blueprint.
Choose **Re-import** to continue. Review incompatible or removed fields and
update existing scripts only if Home Assistant reports that they are out of
date.

![Confirm re-importing the Notify Mobile App Devices blueprint](./docs/images/re-import-blueprint-confirm.png)

**3. Check how many scripts use the blueprint**

The **In use** column on the blueprints page shows the number of scripts created
from that blueprint. In this example, **Notify Mobile App Devices (2026.7.0)**
is in use by two scripts.

![The In use column shows how many scripts use each blueprint](./docs/images/blueprints-in-use.png)

Use the **Show scripts using this blueprint** menu action to open the scripts
that use it. The two example scripts below illustrate the count:

![Scripts that use the Notify Mobile App Devices blueprint](./docs/images/blueprints-in-use-example.png)

Keep existing script calls working; new fields are optional and existing call
data keeps its payload shape.

## How do I call the script from an automation or script?

[![Open your Home Assistant instance and show your scripts.](https://my.home-assistant.io/badges/scripts.svg)](https://my.home-assistant.io/redirect/scripts/?search=Notify+Mobile+App+Devices)

Call the generated script with `action: script.notify_mobile_app_devices`. Put script
variables under `data`, and use `notify_message` for the notification text:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_devices:
    - "<mobile_app_device_id>"
  notify_message: The garage door is open
```

In the automation or script UI, select the script action and enter the fields
in the action data editor. Do not place script variables in the action's
`target` section.

## Why is `notify.mobile_app_<name>` not found?

This blueprint does not call notify services directly. It derives the
`notify.mobile_app_*` service for each selected Mobile App device. Confirm:

1. The Companion App is installed and connected to this Home Assistant instance.
2. The Mobile App integration has a registered device.
3. The selected device has a corresponding notify service.
4. The selected `device_tracker` entity still represents that registration.

Open **Settings -> Devices & services -> Mobile App** and check the registered
device and notification name. If the service is missing, re-register the app
or remove and reconnect the stale registration. The Companion App's
[getting-started documentation](https://companion.home-assistant.io/docs/notifications/)
contains the current troubleshooting steps.

[![Open your Home Assistant instance and show an integration.](https://my.home-assistant.io/badges/integration.svg)](https://my.home-assistant.io/redirect/integration/?domain=mobile_app)

## How do device and person targeting work?

The blueprint accepts selected `device_tracker` entities and optional people.
People are expanded to the registered Mobile App devices associated with those
people. Direct device selections and person-derived devices are merged and
deduplicated.

[![Open your Home Assistant instance and show a list of your people.](https://my.home-assistant.io/badges/people.svg)](https://my.home-assistant.io/redirect/people/)

When adding or editing a person, use **Select the devices that belong to this
person** to associate their device trackers:

![Assign device trackers to a person in Home Assistant](./docs/images/assign-devices-to-a-person.png)

The remaining state filter is `notify_home_or_away`:

[![Open your Home Assistant instance and show your zones.](https://my.home-assistant.io/badges/zones.svg)](https://my.home-assistant.io/redirect/zones/)

- **Home** selects eligible targets currently in a home zone.
- **Away** selects targets outside home zones.
- **Both** selects eligible targets regardless of zone.
- **Prefer Home otherwise Away** prefers home targets and falls back to away
  targets when no home target is eligible.

A stale or duplicate tracker can prevent an otherwise valid selection.
Explicit notify groups are not a replacement for the blueprint's person and
direct-device lists.

## The script ran, but nobody received a notification

A successful script run means validation passed and the script reached its
delivery calls. It does not prove that a target was selected or that the
Companion App delivered the notification.

Check in this order:

1. Open the script trace and verify the merged target list and eligibility
   filter. See Home Assistant's guide to
   [testing automations and viewing traces](https://www.home-assistant.io/docs/automation/testing/#traces).
2. Confirm that at least one Mobile App notify service was selected.
3. Confirm that the notify service exists and accepts the payload.
4. Check device notification permissions and OS notification settings.
5. Check the Companion App logs and the target device for app, OS, or channel
   restrictions.
6. Verify the blueprint and app versions used for the test.

If a service call reports an error, that error is recorded in the script trace
or Home Assistant notification log, but an accepted call can still be suppressed
by the app or operating system.

## Which options work on iOS and Android?

The script filters many options before delivery. Android-only options are not
sent to iOS devices, and iOS-only options are not sent to Android devices.
Ordinary iOS notifications, iOS Live Activities, and Android Live Updates also
use different option sets.

Some options require a minimum app or operating system version. Examples include
Android 16 progress styling and iOS Live Activities. The blueprint does not
change those platform requirements. Use the platform-specific fields and live
suites in this repository to verify the exact behavior.

iOS notification sounds must use a supported sound name from the Companion App.
Text-to-speech does not work as an iOS notification option in the same way as
Android TTS, and Android Auto behavior depends on Android Auto and app support.

## How do tags, clearing, timeout, persistent notifications, and timers work?

Use `data_tag` to identify a notification or Live Activity/Live Update. Reuse
the tag for updates so the app can replace or update the existing item.

Set `notify_message: clear_notification` together with
`data_tag_clear_notification` to clear a tagged notification. The same tag
clears a Live Activity/Live Update through the existing lifecycle fields.

`notify_timeout` and countdown behavior are platform-specific. A countdown
runs on the device but does not automatically remove the notification. iOS
Live Activities require compatible Home Assistant, iOS, and Companion App
versions.

## How can I reduce repeated notifications?

The blueprint does not provide a general notification throttle. Implement
throttling in automation logic instead:

- use a cooldown timer or input helper;
- use a state or threshold trigger instead of re-triggering on small sensor
  changes;
- use a `for:` duration before sending; or
- track the last sent value or time with a helper.

For a one-shot call, mode `single` is usually appropriate. For motion-like
activity, use automation or timer logic that resets only while the condition
continues.

The Companion App also documents its own notification rate limiting and
security behavior in
[Privacy, rate limiting and security](https://companion.home-assistant.io/docs/notifications/notification-details).

## Can I use templates or YAML?

Yes. Templated values can be supplied in automation action data, for example:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_devices:
    - "<mobile_app_device_id>"
  notify_message: "{{ states('sensor.garage_door') }}"
```

Use **Developer Tools -> Actions -> YAML mode** to inspect and test a call.
Developer Tools testing proves the action syntax and script trace for the
provided values; it does not prove device delivery.

[![Open your Home Assistant instance and show your action tools.](https://my.home-assistant.io/badges/tools_actions.svg)](https://my.home-assistant.io/redirect/tools_actions/)

Not every visual-editor field accepts templates. When the Home Assistant editor
does not accept a template, use YAML mode or a native helper instead of adding
unsupported Jinja to the blueprint.

## Can I use notify groups or Node-RED? Why use this script?

You can continue to call Home Assistant notify services, notify groups, or
Node-RED directly. This blueprint centralizes device selection, platform
filtering, validation, and notification payload construction for reusable script
calls.

The blueprint supports:

- direct Mobile App device selection;
- person-to-device expansion and deduplicated mixed targeting;
- cross-platform filtering;
- structured action, progress, icon, attachment, and Live Activity fields; and
- trace-visible validation and targeting diagnostics.

It does not provide a notify response variable. Read device delivery results
from the script trace and Companion App/platform logs rather than assuming an
ordinary script call result means the message reached the screen.
