# Tibia Timer

A simple Tibia-inspired timer that plays an alarm at selected intervals. Use it to track potion durations and other timed intervals.

## Release history

- **Application created:** 2026-12-16 (first `Timer.pyw` commit in the repository history).
- **First release:** v1.0.0 — 2026-12-17.

## Running the app

Run `dist/Tibia Timer.exe`. Python does not need to be installed.

## Using the timer

1. Select a potion from the list, or leave `Choose your potion` selected to set a custom interval.
2. Set the interval in hours, minutes, and seconds under `Signal every`.
3. If `End after` is visible, set how many alarms to play. Enter `0` for no limit.
4. Choose a sound in the Potion Timer section. The alert volume is shared by all timers and is in the Volume section at the bottom.
5. Click `Start potion timer` to begin. Click `Stop potion timer` to stop it.
6. Click `Test sound` to preview the selected sound.

When the Potion Timer reaches the selected signal limit, it skips the selected sound and Andy speaks the completion message. In the Amulet, Ring, and Imbuing sound lists, choosing `Andy` plays the spoken completion message instead of a tone.

The selected sound plays at non-final Potion Timer signals. At the final signal, the selected sound is skipped and Andy says, “Your potion has ended.” Andy is not an option in the Potion sound list. All four timers also play male English voice warnings at five minutes and ten seconds remaining, regardless of the selected sound. For a finite Potion Timer signal limit, warnings only play during the final interval; with no final interval (`End after` is unlimited), Potion warnings are not played. A 10-minute potion interval skips the five-minute warning. `Andy` is available in the Amulet, Ring, and Imbuing sound lists and speaks when one of those timers expires. Andy and the voice warnings use the shared Volume setting and are bundled with the app, so no speech voice or internet connection is needed at runtime.

`End after` defaults to `1` for every timer. It appears for amulet, ring, and imbuing durations up to 60 minutes, and for Potion intervals under 60 minutes. A 60-minute Potion interval hides the field and ends after one interval. When the field is visible, it repeats the duration and stops after the chosen number of signals; `0` means unlimited. Durations over 60 minutes remain one-shot timers.

## Amulet timer

Use the separate `Amulet Timer` section to track an amulet duration while the potion timer runs independently. Select an amulet from `Choose your amulet` to load its listed duration, or enter a custom remaining time in hours, minutes, and seconds. Click `Start amulet timer` to begin; use `Apply time` to adjust the remaining time, including while the timer is running. The amulet has its own sound selection and shares the global alert volume. When it reaches zero, it plays the selected sound, or speaks the completion message if `Andy` is selected.

## Ring timer

Use the separate `Ring Timer` section to track a ring duration independently. Select a ring from `Choose your ring` to load its listed duration, or enter a custom remaining time in hours, minutes, and seconds. Click `Start ring timer` to begin; use `Apply time` to adjust the remaining time, including while the timer is running. Rings have their own sound selection and share the global alert volume. When the timer reaches zero, it plays the selected sound, or speaks the completion message if `Andy` is selected. Preset durations are based on the [TibiaWiki Rings page](https://tibia.fandom.com/wiki/Rings).

## Imbuing timer

Use the separate `Imbuing Timer` section to track an imbuement independently. Select an imbuement from `Choose your imbuement` to load its 20-hour duration, or enter a custom remaining time in hours, minutes, and seconds. Click `Start imbuing timer` to begin; use `Apply time` to adjust the remaining time, including while the timer is running. The imbuing timer has its own sound selection and shares the global alert volume. When the timer reaches zero, it plays the selected sound, or speaks the completion message if `Andy` is selected. Preset durations are based on the [TibiaWiki Imbuing page](https://tibia.fandom.com/wiki/Imbuing).

Use `Apply time` in the Potion Timer section to change the repeating interval while it is running. Potion, amulet, ring, and imbuing timers have separate sound selections and share one volume setting in the bottom `Volume` section.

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
