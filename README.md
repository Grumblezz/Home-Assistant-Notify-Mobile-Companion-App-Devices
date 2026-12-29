# Home Assistant - Notify Mobile Companion App Devices

**Struggling to make use of the notification options of the [Home Assistant Companion App](https://companion.home-assistant.io) on your mobile device? Then this script can help you in the right direction.**

Ever gone through all of the options of the [Companion app](https://companion.home-assistant.io/docs/notifications/notifications-basic)?, then you may have lost your self :thinking: in all of the options you can pick you might be dazzled :dizzy_face: what you can do with it, let alone reapply it in another automation :confused:.

And so I noticed over the last year or so that I made more and more use of the notifications via the Home Assistant Companion App on the various mobile devices, and I loved it so much that I applied it for many automations. During that journey I was struggling with adding and fixing the code in various automations (there are +/- 40 automations where I was using it) so maintaining all of it was a nightmare. And thus I made one script that has all the logic in it to notify all or specific devices, which have the app installed, and let the automation call the script. And meanwhile use the [selectors](https://www.home-assistant.io/docs/blueprint/selectors) to have a UI to guide the process with all sorts of options.

![This is an image](./docs/images/notify_devices.png)

***Note***
*Most of our mobile devices at home are Android based, so the script is build to favour Android, but there are various options for the iOS users :nerd_face:.*

I tried to add as many options as I went along (all options are from the [Introduction | Home Assistant Companion Docs](https://companion.home-assistant.io/docs/notifications/)), but not every thing is there (yet), but it should get you quite far (hopefully :smiley: ).

## Features of this script

* Use an UI to select options instead of reading the documentation 😵‍💫🥴🤔🥲🥱😫😝

* Able to send notifications to one or more specific device(s) or all devices
* Expand selected people to their registered Mobile App devices, and combine those people with direct device selections
* Send notifications based on the device(s) state:
  * Home
  * Away
  * Both (Home and Away)
* Send notifications to Android and iOS devices (!). The script then filters the input to what is supported per platform. Thus Android features are not send to iOS devices and visa versa.
* Send notifications with actionable actions. The script then filters the actions per  platform. Thus Android actions are not send to iOS devices and visa versa.
* Support notifications with camera images/live feed for camera devices, also for [Google Nest camera devices](https://www.home-assistant.io/integrations/nest/) (!).

## Where to start?

This blueprint requires Home Assistant Core 2026.7.0 or later.

* First thing is of course following the [Getting Started](https://companion.home-assistant.io/docs/getting_started/) to configure and install the Home Assistant Companion App
* Once the Home Assistant Companion App is installed and connected you should have a devices in the [Integrations section](https://www.home-assistant.io/integrations/mobile_app/)

## Then what?

* Click on this link to [![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FGrumblezz%2FHome-Assistant-Notify-Mobile-Companion-App-Devices%2Fblob%2Fmain%2Fnotify_devices.yaml)
* Follow the instuctions to create a new script.
* Go to the Developer Tools → Services and test the new script [![Open your Home Assistant instance and show your service developer tools.](https://my.home-assistant.io/badges/developer_services.svg)](https://my.home-assistant.io/redirect/developer_services/)
  * Use the 'Go to YAML mode' and click on the "Fill example data" to send notification example to all mobile devices :nerd_face:
  * Try out the examples (at the end of this article)
* Use the script in your automation to send notifications to your mobile device :partying_face: :partying_face: :partying_face:

## FAQ and troubleshooting

See [Frequently asked questions](./FAQ.md) for setup, targeting, delivery
troubleshooting, platform limitations, templates, and notification throttling.

## Release and dependency maintenance

Releases use the date-based tag format `YYYY.MM.DD`, matching the
`**Version: YYYY.MM.DD**` value displayed in `notify_devices.yaml`. A tag publish
is allowed only when that tag exactly matches the blueprint version. The release
workflow runs formatting, linting, Python tests, and offline payload checks before
creating a GitHub Release with categorized commit notes.

Dependabot checks `pyproject.toml` and `uv.lock` weekly and opens pull requests
for dependency updates. Ordinary pushes and pull requests do not create releases;
only a matching version tag triggers release publication.

## Usefull examples

### Person and direct-device targeting

Select one or more Home Assistant people to notify their associated registered
Mobile App devices:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_people:
    - person.alice
    - person.bob
  notify_message: The garage door is open
```

People and direct devices can be combined. A device selected through both fields
is sent one notification, and zone, exclusion, and Home/Away filters apply after
the merged list is deduplicated:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_people:
    - person.alice
  notify_devices:
    - "<android_test_device_id>"
  exclude_notify_devices:
    - "<device_id_to_exclude>"
  notify_home_or_away: Both
  notify_message: Mixed person and direct-device notification
```

### Live Activity / Live Update lifecycle

Use `data_live_update: true` with a valid `data_tag` to start or update a
Companion App Live Activity on iOS or Live Update on Android. Reuse the same tag
for later updates. Android Live Updates require `notify_title`; iOS activity
titles are also sent when provided.

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: Washing Machine
  notify_message: Cycle started
  data_critical_text: Washing
  data_tag: washer_cycle
  data_live_update: true
```

Send the same payload with a new `notify_message` and the same tag to update the
live update in place. `data_live_update: false` emits `live_update: false`; it
does not clear or dismiss the notification:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_message: Stop live update state
  data_tag: washer_cycle
  data_live_update: false
```

`data_live_update: false` can be combined with the script's other supported
notification fields. It does not replace or clear `notify_message`. The existing
`notify_message: clear_notification` and `data_tag_clear_notification` controls
remain the supported clear mechanisms.

`data_live_update` must be Boolean. Tags must contain only letters, numbers,
hyphens or underscores, and must be no longer than 64 characters. iOS Live
Activities require iOS/iPadOS 17.2 or later, Home Assistant Core 2026.7.0 or
later, and successful token sync between the app and Home Assistant. Android
Live Updates require Android 16 or later. iOS rate limits can throttle or reject
frequent starts and updates; trigger on meaningful state changes instead of
polling or sub-minute updates.

#### Status text and quiet updates

After starting the washing machine activity above, reuse its tag to update the
message and short supplementary status text without alerting again:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: Washing Machine
  notify_message: Rinse cycle in progress
  data_tag: washer_cycle
  data_live_update: true
  data_critical_text: Rinsing
  data_silent: true
  data_alert_once: true
```

`data_critical_text` works on both platforms. On Android, an active chronometer
replaces it in the status bar chip. On iOS, percentage progress takes its place
on the Lock Screen, but the status text can still appear in the compact Dynamic
Island on supported devices.

`data_silent` is the iOS-only quiet option for Live Activities. iOS may delay or
batch these lower-priority updates, so reserve it for non-urgent changes.
Android uses the existing `data_alert_once`, which also works on ordinary tagged
Android notifications. Neither option silences the initial alert. The two new
fields do not affect ordinary notifications or clear commands.

#### Live timers

Set `data_chronometer_seconds` to a positive whole number of seconds to start a
countdown in an iOS Live Activity or Android Live Update. The phone runs the
timer without further pushes. Supplying the duration enables the timer; no
separate toggle is needed.

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: Washing Machine
  notify_message: Cycle in progress
  data_tag: washer_cycle
  data_live_update: true
  data_chronometer_seconds: 2700
```

This sends numeric `when: 2700` with `chronometer: true` and
`when_relative: true`. Sending the same duration in a later update sets the
deadline relative to that update; use an absolute timestamp if updates need to
keep a fixed deadline. Set `data_chronometer` to the reference date/time and
`data_chronometer_enable: true` for an absolute timer. A past reference counts
up; a future one counts down. The existing Android timer also works without
`data_live_update`. Ordinary iOS notifications receive no timer fields.

Do not supply both a duration and an absolute timestamp. Invalid duration
values, conflicting inputs, and a duration without `data_live_update: true`
stop the script before any notifications are sent. Clear the activity using
the same tag without timer fields, as above.

#### iOS Live Activity visual customization

Add any of these optional fields to style an iOS Live Activity countdown:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: Washing Machine
  notify_message: Cycle in progress
  data_tag: washer_cycle
  data_live_update: true
  data_chronometer_seconds: 2700
  data_background_color: [16, 24, 32]
  data_text_color: [255, 255, 255]
  data_progress_bar_color: [76, 175, 80]
  data_progress_bar_direction: increasing
  data_relevance_score: 0.8
```

The color picker returns a list of three RGB values even if you enter hex
in the picker. The script converts the list to hex for delivery. YAML calls
can also use quoted hex strings or CSS color names. The background and text colors
style the Lock Screen card, not the Dynamic Island. Omit the colors to use the
app's defaults: black for the background, contrasting text, and the icon tint
for the bar. A countdown bar drains by default. Choose `increasing` to make it
fill or `decreasing` to make it drain; neither changes the displayed time.

`data_relevance_score` is a [Companion App beta feature](https://companion.home-assistant.io/docs/notifications/live-activities/#ordering-multiple-activities).
Scores range from `0` to `1`, and new activities default to `0.5`. Higher scores
prioritize activities on the Lock Screen and on iPhones with a Dynamic Island.
Repeat the desired score on each same-tag update; omission may not preserve a
previous score.

The script sends only the supplied options, and only on iOS Live Activity
starts and updates. Android, ordinary iOS notifications, and clear commands
do not receive them. Invalid scores or directions stop the script before any
notifications are sent.

### Notification icons

Use `data_notification_icon` to choose an MDI icon and `data_notification_color`
to set the Android notification tint. On iOS, set `data_ios_communication_icon:
true` and provide a non-empty `notify_title` to show a sender avatar on a
standard notification. The title becomes the sender name. For an iOS MDI
avatar, `data_notification_color` sets the background and
`data_notification_icon_color` sets the glyph tint. Omit either color to use
the app's theme background or white glyph, respectively.

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: Laundry
  notify_message: The wash is done
  data_ios_communication_icon: true
  data_notification_icon: mdi:washing-machine
  data_notification_icon_color: [255, 255, 255]
  data_notification_color: [3, 169, 244]
```

For standard notifications, `data_icon_url` accepts a public HTTP(S) image URL
or a Home Assistant path such as `/local/icons/laundry.png`. On iOS it replaces
the MDI avatar and both colors; the communication icon toggle and title are
still required. On Android, an `image` attachment takes precedence over the
URL icon without changing the MDI status bar icon. Omit the icon options to
keep the app's default appearance.

For a Live Activity or Live Update, use `data_notification_icon` and set
`data_notification_color` once to tint the MDI icon on both platforms. Set
`data_notification_icon_color` only if you want a different tint on iOS.
The communication toggle and URL icon do not apply. Use
`data_background_color` separately for the iOS Lock Screen card.

### Android notification channel settings

On Android 8.0+, send the first notification to a new, explicitly named
channel to set its vibration pattern and notification LED color. The settings
belong to the channel on each device, not to individual notifications:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_message: Someone is at the door
  data_channel: Doorbell alerts
  data_vibration_pattern:
    - duration_ms: 0
    - duration_ms: 250
    - duration_ms: 100
    - duration_ms: 250
  data_led_color: [45, 245, 109]
```

Use either option or both. Add one numeric `duration_ms` entry per interval in
the vibration pattern. Use non-negative whole milliseconds alternating off and
on, with `0` as the first value to start immediately. The script converts the
entries to the comma-separated string the Companion App expects.
Choose the LED color with the RGB picker or pass `[red, green, blue]` values
from 0 to 255 in YAML. The script sends a hex color to Android; the device
needs a compatible notification light. Apple devices receive neither setting. Android versions
before 8.0 have no channels, so these settings are not saved as channel defaults.

To change an existing channel, use Android's notification settings where
available or choose a new channel name. Removing and reusing a channel
restores its settings rather than resetting them. The existing `data_importance`
option is unchanged; the Companion App can lower a channel's importance if the
user has not modified the channel settings. Device Ring `On` uses `alarm_stream`
for non-TTS notifications; turn it off to set defaults for another channel.
See the [Companion App channel documentation](https://companion.home-assistant.io/docs/notifications/notifications-basic/#notification-channels).

### Cross-platform progress notifications

Use `data_progress` to send a whole-number percentage from 0 to 100. Without
progress segments, the script sends `progress_max: 100`. Send updates with the same tag
to replace the existing notification. Android supports percentage progress in normal
notifications and Live Updates. iOS supports percentage progress only in Live
Activities; ordinary iOS notifications receive no progress keys. If any progress mode is requested
without an explicit non-empty `data_tag`, the script logs a warning and
continues. Set a unique tag even when another option provides a default tag.

Start with `data_progress_indeterminate: true` to show an animated bar while
the percentage is unknown:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: File transfer
  notify_message: Preparing the file transfer
  data_tag: file-transfer
  data_progress_indeterminate: true
```

Once the percentage is known, send an update with the same tag and
`data_progress: 50` (without `data_progress_indeterminate`). Send another
update when the percentage changes; the script does not update it automatically.
To remove the bar while keeping the notification, send an update with that
same tag and `data_progress_remove: true` instead.

Use only one progress mode per call. Invalid percentages, non-boolean
toggles, or conflicting modes stop the script before any notifications are
sent. Setting either toggle to `false` has the same effect as omitting it.

#### Styled progress on Android 16+

Add `data_progress_style` to a `data_progress` notification on Android 16 or
later with a Companion App version that supports beta progress styling.
In the action editor, add segment and milestone rows, select MDI icons, and
enter optional hex colors. The YAML field names and format are the same.
This example sends 75%, or 45 out of 60 units:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: File transfer
  notify_message: Uploading the files
  data_tag: file-transfer-styled
  data_progress: 75
  data_progress_style:
    progress_segments:
      - length: 20
      - length: 40
        color: "#00897b"
    progress_points:
      - position: 20
    progress_start_icon: mdi:folder
    progress_end_icon: mdi:check
    progress_tracker_icon: mdi:upload
    progress_tracker_color: "#ffde03"
```

Send another call with the same tag and styling, changing `data_progress` to
`100` to complete the bar. To remove it, send another update with that tag and
`data_progress_remove: true`, omitting both `data_progress` and `data_progress_style`.

Supply at least one styling option. Use positive whole numbers for segment
lengths and milestone positions. With segments, the script scales the percentage
to their total and rounds to the nearest whole unit (halves round up). Milestones
are positions in those units and cannot exceed the total. Without segments,
the maximum stays 100. For colors,
use quoted hex strings such as `"#00897b"`. Each icon has a matching optional
color (`progress_start_color`, `progress_end_color`, or `progress_tracker_color`).

Older Android devices can use the same `progress` and `progress_max` values to
display a regular bar without styling. The Companion App suppresses video
attachments and ignores indeterminate progress when styling is active. The
script only accepts styling with determinate percentage progress. See the
[Companion App styling reference](https://companion.home-assistant.io/docs/notifications/notifications-basic/#styling-the-progress-bar).

#### Testing in Developer Tools

In **Developer Tools → Template**, copy the blueprint's `servicedata` template
body (without its YAML indentation) and prepend test variables, for example:

```jinja
{% set manufacturer = "Google" %}
{% set notify_message = "Progress test" %}
{% set data_tag = "progress-test" %}
{% set data_progress = 50 %}
```

Check that the resulting `data` contains `progress: 50` and
`progress_max: 100`. Repeat with 0 and 100. Replace the `data_progress` line
with `{% set data_progress_indeterminate = true %}` to check for `progress: 0`
and `progress_indeterminate: true` on Android. Replace it with
`{% set data_progress_remove = true %}` to check for `progress: -1` without
other progress keys. Change `manufacturer` to `"Apple"` and set
`data_live_update: true` to verify that iOS Live Activities receive
`progress: 50` and `progress_max: 100`. An ordinary iOS notification receives
no progress keys. With no progress option set, the notification
should also have no progress keys.

Template testing inspects the payload only. Test validation through a script
run and its trace, including negative, over-100, fractional, nonnumeric and
boolean values for the percentage, non-boolean toggles, and pairs of active
progress modes. These must fail
before notifying devices. Test visible replacement and removal on a selected
Android device; verify a selected iOS device still gets a normal notification.

### Example 1: Send a persistent notification, that the user can’t remove

```yaml
service: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  data_notification_icon: mdi:human-greeting-variant
  notify_title: Example 1
  notify_message: Send a persistent notification, that the user can't remove
  data_group: Example
  data_tag: Use this tag when you need to remove it
  data_importance: high
  data_sticky: true
  data_persistent: true
```

### Example 2: Send a clean_persistent notification, so the notification is removed

```yaml
service: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  data_tag: Use this tag when you need to remove it
  data_importance: high
  notify_message: clear_notification
```

### Example 3: Send a persistent notification, that the user can’t remove, but automatically is removed

```yaml
service: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  data_notification_icon: mdi:human-greeting-variant
  notify_title: Example 3
  notify_message: Send a persistent notification, that the user can't remove
  data_group: Example
  data_tag: Use this tag when you need to remove it
  data_importance: high
  data_sticky: true
  data_persistent: true
  data_timeout: 30
```

### Example 4

Attach media to a notification. Select a camera or an image entity in the
editor, or pass a media path or URL as `data_camera` in YAML. Android uses a
snapshot for `camera.*`; iOS can show a stream if the camera supports MJPEG.
An `image.*` entity sends a still image to both platforms via
`/api/image_proxy/<entity_id>`. Existing Nest event media paths still work.

**More information:**

* <https://companion.home-assistant.io/docs/notifications/notification-attachments>
* <https://www.home-assistant.io/integrations/nest/>

**Examples:**

* data_camera: camera.name
* data_camera: image.name
* data_camera: /api/nest/event_media/{\{trigger.event.data.device_id}}/{\{trigger.event.data.nest_event_id}}/thumbnail
* data_camera: /api/nest/event_media/{\{trigger.event.data.device_id}}/{\{trigger.event.data.nest_event_id}}
* data_camera: /media/local/video.mp4
* data_camera: <https://example.com/video.mp4>
* data_camera: /media/local/photo.jpg
* data_camera: <https://example.com/image.jpg>
* data_camera: /media/local/audio.mp3
* data_camera: <https://example.com/audio.mp3>

```yaml
service: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  data_notification_icon: mdi:cctv
  notify_title: Camera
  notify_message: Send a camera picture notification
  data_group: Camera
  data_importance: high
  data_sticky: true
  data_camera: camera.name
```

 Sends a Nest camera image file

```yaml
service: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  data_notification_icon: mdi:cctv
  notify_title: Camera
  notify_message: Send a Nest camera picture notification
  data_group: Camera
  data_importance: high
  data_sticky: true
  data_camera: >- 
    /api/nest/event_media/{{trigger.event.data.device_id}}/{{trigger.event.data.nest_event_id}}/thumbnail
```

For standard iOS notifications, **iOS attachment options** controls how the
app displays and downloads the media. Options are independent and omitted by
default. Android ignores these settings and still uses `data_camera`.

```yaml
action: script.notify_mobile_app_devices
data:
  notify_devices: ["<ios_test_device_id>", "<android_test_device_id>"]
  notify_message: Latest package image
  data_camera: image.package
  data_ios_attachment:
    hide-thumbnail: true
    lazy: true
```

Set `url` to an HTTP(S) URL or a Home Assistant path to override `image`,
`video`, or `audio` on iOS. Set `content-type` to a file extension without a dot
(for example, `jpg`) if it cannot be inferred. For a camera stream,
`content-type` and `hide-thumbnail` can control its preview.
`hide-thumbnail` shows the media only after expansion; `lazy` defers
downloading until the notification is viewed and requires iOS Companion App
2021.5 or later.

The device must be able to reach the media when downloading it. For private
files, prefer authenticated `/media/local/...` over public `/local/...`.
The [Companion media limits](https://companion.home-assistant.io/docs/notifications/notification-attachments/#supported-media-types)
are 10 MB for images (JPEG, GIF, PNG), 50 MB for videos (MPEG, MPEG2, MPEG4,
AVI), and 5 MB for audio (AIFF, WAV, MP3, MPEG4 Audio; iOS only).

### Example 5

Actionable notifications are a unique type of notification as they allow the user to add buttons to the notification which can then send an event to Home Assistant once clicked. This event can then be used in an automation allowing you to perform a wide variety of actions. These notifications can be sent to either iOS or Android.

**Some useful examples of actionable notifications:**

* A notification is sent whenever motion is detected in your home while you're away or asleep. A "Sound Alarm" action button is displayed alongside the notification, that when tapped, will sound your burglar alarm.
* Someone rings your front doorbell. You receive a notification with a live camera stream of the visitor outside along with action buttons to lock or unlock your front door.
* Receive a notification whenever your garage door opens with action buttons to open or close the garage.

Read the [actionable notifications documentation](https://companion.home-assistant.io/docs/notifications/actionable-notifications#building-actionable-notifications).

In the visual editor for `script.notify_mobile_app_devices`, use **Custom Actions** to
add, edit, remove, or reorder notification buttons. Enter an **Action ID** and
**Button title** for each row. Choose `URI`, `CALL`, `OPEN`, or `REPLY` from
the dropdown, or type a custom action ID. Leave optional fields unset if you
don't need them. For an Android navigation button, use `URI` as the action ID. The URI
field accepts dashboard paths (such as `/lovelace/overview`) as well as web
URLs and supported app-specific schemes.

Requiring device unlock is supported on iOS and Android 12 or later. On iOS,
providing a URI opens the app in the foreground. Button icons use `sfsymbols:`
names and require iOS 15 and Companion App 2021.10 or later.

To edit keys not shown in the form, switch the script call to **Edit in YAML**.
Existing YAML calls still use `data_actions` as an ordered list of mappings,
as shown below.

**This script filters the actions per device. This means you can send information to Android and iOS device simultaneously 🙂 .**

```yaml
service: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  data_notification_icon: mdi:gesture-tap-button
  notify_title: Actionable Notifications
  notify_message: Send a notification with actions to Android and iOS device
  data_group: Notifications
  data_importance: high
  data_actions:
    - action: ALARM
      # This is visible on both devices
      title: Sound Alarm
    - action: SILENCE
      # This is visible on both devices, but the icons are only shown on iOS devices
      title: Silence Alarm
      icon: sfsymbols:bell.slash
    - action: URI
      # This is visible on both devices
      title: Open Url
      uri: https://google.com
    - action: "URI"
      # This is only visible on Android devices
      title: "Open an Android app"
      # Name of package for application you would like to open
      uri: "app://com.twitter.android"
    - action: "OPEN"
      # This is only visible on iOS devices
      title: "Open iOS URL"
      uri: "https://google.com"
    - action: "CALL"
      # This is only visible on iOS devices
      title: "Call - iOS only"
      uri: "tel:2125551212"
```

### Example 6

Tap a notification to run an existing iOS Shortcut whose name exactly matches
`data_shortcut.name`. The notification does not create a Shortcut.

#### Simple: run a Shortcut with a fixed scene

If the Shortcut already has a specific scene selected with **Activate scene**,
the scene is configured on the iPhone. No inputs are needed in the notification:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  notify_title: Evening routine
  notify_message: Run the evening lights
  data_shortcut:
    name: Home Assistant - Evening routine
```

Create an **Home Assistant - Evening routine** Shortcut in **Shortcuts** and add
**Home Assistant → Activate scene**, selecting the scene there. Tapping the
notification runs that fixed scene.

#### Advanced: pass values into a parameterized Shortcut

Use `inputs` when the notification should provide values for the Shortcut to
read. Every value must be a string. Here the caller passes a room label and a
scene entity ID:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_home_or_away: Both
  notify_title: Choose a scene
  notify_message: Apply the selected scene
  data_shortcut:
    name: Home Assistant - Apply scene
    inputs:
      scene_entity_id: scene.living_room_evening
      room_name: Living Room
    ignore_result: ignore
```

In **Shortcuts**, create a Shortcut named exactly **Home Assistant - Apply scene**:

1. Use **Get Dictionary Value** with the incoming **Shortcut Input** as the
 dictionary and `scene_entity_id` as the key.
2. Add a **Dictionary** with key `entity_id`; set its value to the result from
 **Get Dictionary Value**.
3. Add **Home Assistant → Perform action**, select the server and
 `scene.turn_on`, then pass the Dictionary output as **Action data**.
4. If needed, get `room_name` from **Shortcut Input** too and use it elsewhere
 in the Shortcut (for example, in a confirmation). It does not select a scene.

Apple's guides explain [Dictionaries](https://support.apple.com/guide/shortcuts/dictionaries-apd43b69f337/ios)
and the [Get Dictionary Value action](https://support.apple.com/guide/shortcuts/get-dictionary-value-action-apdf01294032/ios).

Use the actual scene entity ID from Home Assistant. A Hue scene is a scene
entity that already identifies its configured lights; `scene.turn_on` needs
that entity ID, not a separate area. In this advanced version, use
**Perform action → `scene.turn_on`**, not **Activate scene**, because Activate
scene has a fixed selection. To let the iPhone user choose at run time, add
**Ask for Input** or **Choose from List** and pass its selected scene entity ID
as `entity_id`; the list must be provided by the Shortcut or generated with
additional logic.

After a normal Shortcut run completes, the iOS Companion App opens Home Assistant
and fires `ios.shortcut_run` with `status`, `result`, `error`, `input`, and `name`.
`ignore_result` is an optional string (for example, `ignore`) that prevents
reopening Home Assistant and suppresses that event. Android and Live
Activity/Live Update payloads ignore the Shortcut mapping.

Read the Companion App documentation for
[executing a Shortcut via notifications](https://companion.home-assistant.io/docs/integrations/siri-shortcuts/#executing-a-shortcut-via-home-assistant-notifications).

### Example 7: advanced raw payload

Use `data_raw_payload` only for notification options that do not have a regular
field in this script. Put an option directly under `data_raw_payload` when both
Android and iOS should receive it. Add it under `android` or `ios` when it is
for only one platform:

```yaml
action: script.notify_mobile_app_devices
data:
  notify_title: Advanced payload
  notify_message: Future notification option
  data_raw_payload:
    custom_nested:
      first: one
      second: two
    android:
      android_only_key: android value
    ios:
      ios_only_key: ios value
```

Do not repeat an option that already has a field above. For example, use
`data_tag` instead of adding `tag` here. Extra options are ignored for spoken
notifications, clear notifications, channel-removal commands and
Live Activity/Live Update notifications.

The Companion App decides whether an extra option works. It may require a
specific app or operating system version, and it may stop working after an app
update.

## Testing and validation

See the [testing and validation guide](./TESTING.md) for offline payload
checks, test environment setup, and live-device testing instructions.

I hope that it helps you as much as it did for me :robot:. Happy notifying!
