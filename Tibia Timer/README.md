# Tibia Timer

A simple Tibia-inspired timer that plays an alarm at selected intervals. Use it to track potion durations and other timed intervals.

## Running the app

Run `dist/Tibia Timer.exe`. Python does not need to be installed.

## Using the timer

1. Select a potion from the list, or leave `Choose your potion` selected to set a custom interval.
2. Set the interval in minutes and seconds under `Signal every`.
3. Set how many alarms to play under `End after (signals)`. Enter `0` for no limit.
4. Choose a sound in the Potion Timer section. The alert volume is shared by all timers and is in the Volume section at the bottom.
5. Click `Start potion timer` to begin. Click `Stop potion timer` to stop it.
6. Click `Test sound` to preview the selected sound.

When the timer reaches the selected signal limit, it plays the regular alarm followed by a separate completion sound, then stops.

## Amulet timer

Use the separate `Amulet Timer` section to track an amulet duration while the potion timer runs independently. Select an amulet from `Choose your amulet` to load its listed duration, or enter a custom remaining time in minutes and seconds. Click `Start amulet timer` to begin; use `Apply time` to adjust the remaining time, including while the timer is running. The amulet has its own sound selection and shares the global alert volume. When it reaches zero, its selected alarm and completion sound play.

## Ring timer

Use the separate `Ring Timer` section to track a ring duration independently. Select a ring from `Choose your ring` to load its listed duration, or enter a custom remaining time in minutes and seconds. Click `Start ring timer` to begin; use `Apply time` to adjust the remaining time, including while the timer is running. Rings have their own sound selection and share the global alert volume. When the timer reaches zero, its selected alarm and completion sound play. Preset durations are based on the [TibiaWiki Rings page](https://tibia.fandom.com/wiki/Rings).

Use `Apply time` in the Potion Timer section to change the repeating interval while it is running. Potion, amulet, and ring timers have separate sound selections and share one volume setting in the bottom `Volume` section.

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
- `images/rest images` contains the application and window icon files.
