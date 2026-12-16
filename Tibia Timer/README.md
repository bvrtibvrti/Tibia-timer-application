# Tibia Timer

A simple Tibia-inspired timer that plays an alarm at selected intervals. Use it to track potion durations and other timed intervals.

## Running the app

Run `dist/Tibia Timer.exe`. Python does not need to be installed.

## Using the timer

1. Select a potion from the list, or leave `Custom (manual)` selected to set a custom interval.
2. Set the interval in minutes and seconds under `Signal every`.
3. Set how many alarms to play under `End after (signals)`. Enter `0` for no limit.
4. Choose one of the five sounds and adjust the volume.
5. Click `Start` to begin. Click `Stop` to stop the timer.
6. Click `Test sound` to preview the selected sound.

When the timer reaches the selected signal limit, it plays the regular alarm followed by a separate completion sound, then stops.

## Building the EXE

The project requires Python with Tkinter and PyInstaller. From the project folder, run:

```powershell
pyinstaller --noconfirm "Timer.spec"
```

The generated executable will be in the `dist` folder.

## Image assets

- `images/potion icons` contains the potion graphics used in the selection menu.
- `images/rest images` contains the application and window icon files.
