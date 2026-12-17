# Tibia Timer

A simple Tibia-inspired timer that plays an alarm at selected intervals. Use it to track potion durations and other timed intervals.

## Release history

- **v1.3.13 — Settings compatibility:** Application settings now load correctly when the JSON file contains a UTF-8 BOM. Saving settings rewrites the file as normal UTF-8 to prevent the warning on future launches.
- **v1.3.12 — Multiple imbuement mode:** Added `Multiple imbuement` to every Imbuing timer dropdown. When two or more marked timers reach the same warning or finish within five seconds, only one combined alert is played after the matching timer group finishes.
- **v1.3.11 — Separate Imbuing alerts:** Each Imbuing timer plays its own completion or warning alert; overlapping alerts are not combined into a single sound.
- **v1.3.9 — Sound controls:** Removed sound selection and Test sound controls from Amulet, Ring, and Imbuing timers. Sound selection remains available only in the Potion Timer.
- **v1.3.8 — Amulet and Ring:** Removed the `End after` control from Amulet and Ring timers. Both now run as a single countdown and finish after the configured remaining time.
- **v1.3.7 — Global Start:** Replaced the Volume heading in the bottom card with a `Start all timers` button that starts every stopped, configured timer. Renamed the Imbuing group button to `Start all imbement timers`.
- **v1.3.6 — Complete theme switching:** The standard theme is named `Classic`. Switching themes now recolors all application sections, controls, menus, text, and canvases, not only the header. Stone and Midnight remain available palettes.
- **v1.3.3 — Help and End after:** Added a `How to use` tile in the upper-right corner with short timer instructions. Replaced the `0=unlimited` hint with a dynamic countdown explanation such as `1 = 10 min  •  0 = unlimited`. The welcome popup explains that the app is not a bot and is not directly connected to the game client.
- **v1.3.2 — Welcome popup:** Added an English welcome popup shown on startup, with an email address that copies to the clipboard when clicked and a `Do not show this again` checkbox. The application and welcome popup open in the center of the screen.
- **v1.3.1 — Sound selection refinement:** Removed Andy and the no-op `Choose your sound` entry from sound dropdowns. The placeholder remains visible when no sound is selected. `Reset all presets` clears the saved sound choices.
- **v1.3.0 — UI and preferences:** Added the Tibia-inspired pixel style and five selectable alert tones. The application uses the fixed Small size. Expanded Reset all presets to clear all timer states and remove Imbuing rows.
- **v1.2.0 — Multiple Imbuing timers:** Added independent Imbuing countdowns, Add/Remove controls, Start all timers, and the empty initial state.
- **v1.1.0 — Timer and voice improvements:** Added automatic voice completion messages and warnings, plus improved remaining-time editing and End after behavior.
- **v1.0.0 — Initial release:** Introduced the Potion, Amulet, Ring, and Imbuing timers.

These version numbers summarize the feature milestones documented in the project; they are not Git tags.

## Running the app

Run `dist/Tibia Timer.exe`. Python does not need to be installed.

## Using the timer

1. Select a potion from the list, or leave `Choose your potion` selected to set a custom interval. Returning to `Choose your potion` from a preset resets the timer; an already-entered custom interval is preserved.
2. Set the interval in hours, minutes, and seconds under `Signal every`.
3. If `End after` is visible, set how many alarms to play. Enter `0` for no limit.
4. Choose a sound in the Potion Timer section. The alert volume is shared by all timers and is in the Volume section at the bottom.
5. Click `Start potion timer` to begin. Click `Stop potion timer` to stop it.
6. Click `Test sound` to preview the selected sound.

When no Potion sound is selected, the sound control displays `Choose your sound`; it is not an item in the dropdown. The Potion sound is saved automatically and restored at the next launch. `Reset all presets` clears it.

The application uses a fixed `Small` size (75% scaling); there is no size-selection tile.

Applying a zero Potion interval while idle displays `00:00:00` and `Ready`. Applying zero while the timer is running ends it and plays Andy's completion message.

When the Potion Timer reaches the selected signal limit, it skips the selected sound and Andy speaks the completion message. Andy is not selectable in any sound dropdown; completion messages and voice warnings are played automatically.

The selected sound plays at non-final Potion Timer signals. At the final signal, the selected sound is skipped and Andy says, “Your potion has ended.” All timers play male English voice warnings at five minutes and ten seconds remaining, regardless of the selected sound. Amulet and Ring timers are single countdowns. Each imbuing countdown tracks its own warning state. A 10-minute potion interval skips the five-minute warning. Andy and the voice warnings use the shared Volume setting and are bundled with the app, so no speech voice or internet connection is needed at runtime.

Amulet and Ring timers are one-shot countdowns. On expiry, Andy announces completion. Imbuing has no repeat option; each imbuing countdown ends independently and plays Andy's completion message.

Potion timers use `End after` to repeat an interval and stop after the chosen number of signals; `0` means unlimited. It appears for Potion intervals under 60 minutes. A 60-minute Potion interval hides the field and ends after one interval. Amulet, Ring, and Imbuing timers are one-shot countdowns and do not show `End after`. Durations over 60 minutes remain one-shot timers.

## Amulet timer

Use the separate `Amulet Timer` section to track an amulet duration while the potion timer runs independently. Select an amulet from `Choose your amulet` to load its listed duration, or enter a custom remaining time in hours, minutes, and seconds. Click `Start amulet timer` to begin; editing the remaining time updates the running timer automatically.

## Ring timer

Use the separate `Ring Timer` section to track a ring duration independently. Select a ring from `Choose your ring` to load its listed duration, or enter a custom remaining time in hours, minutes, and seconds. Click `Start ring timer` to begin; editing the remaining time updates the running timer automatically. Preset durations are based on the [TibiaWiki Rings page](https://tibia.fandom.com/wiki/Rings).

## Imbuing timer

Use the separate `Imbuing Timer` section to track multiple imbuements at once. It starts empty; click the centered `Add imbuement` button to add the first row. Each row has its own imbuement selection, remaining time, progress, and Start/Stop controls. Select an imbuement to load its 20-hour duration, or enter a custom remaining time in hours, minutes, and seconds. Editing an active countdown updates it automatically. Use `Add imbuement` to create more timers and `Remove` to delete a row; removing the last row returns to the empty view. `Start all imbement timers` starts every stopped row with a non-zero time and leaves already running rows alone. On expiry, Andy announces completion. Preset durations are based on the [TibiaWiki Imbuing page](https://tibia.fandom.com/wiki/Imbuing).

Use `Reset all presets` in the Volume section to stop all timers, return their selections and times to their initial values, reset all sound choices to `Choose your sound`, and remove all Imbuing rows. The Imbuing section returns to its empty view.

Editing a timer's remaining-time fields while idle immediately previews the clock and bar. Editing a running timer updates its countdown automatically. Only the Potion Timer has a sound selection. All timers share one alert volume setting.

## Building the EXE

The project requires Python with Tkinter and PyInstaller. From the project folder, run:

```powershell
pyinstaller --noconfirm "Timer.spec"
```

The generated executable will be in the `dist` folder.

## Image assets

- `images/potion icons` contains the potion graphics used in the selection menu.
- `images/amulets` contains the amulet graphics used in the amulet timer.
- `images/rings` contains the ring graphics used in the ring timer.
- `images/imbuing` contains the transparent imbuement graphics used in the imbuing timer.
- `images/rest images` contains the application and window icon files.
