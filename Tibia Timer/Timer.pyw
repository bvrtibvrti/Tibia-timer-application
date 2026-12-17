#!/usr/bin/env python3
"""Timer Tibia: plays a sound every X minutes until you press Stop.

Example: every 10 minutes = a sound each time a 10-minute potion runs out.
Works on Windows, macOS and Linux. Needs only Python 3 with tkinter.
"""
import glob
import ctypes
import io
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
import wave
from tkinter import messagebox

# ---------------------------------------------------------------- theme ----
# Dark stone panels, bronze edges, and high-contrast Tibia gold.
BG = "#17130f"
PANEL = "#35291f"
BTN = "#65482d"
BTN_HOVER = "#856039"
BAR_BG = "#100d0a"
INPUT_BG = "#1d1711"
LIGHT = "#b58a4d"
EDGE = "#8f6c3e"
TEXT = "#ead9b0"
MUTED = "#aa966e"
YELLOW = "#f3ca5e"
SHADOW = "#080604"
RED_TXT = "#e05b4f"
GREEN_TXT = "#73c94a"

FONT = "Courier New"
APP_VERSION = "v1.3.13"
APP_SIZE_SCALES = {
    "Small": 0.75,
}

THEME_PRESETS = {
    "Classic": {
        "BG": "#17130f", "PANEL": "#35291f", "BTN": "#65482d",
        "BTN_HOVER": "#856039", "BAR_BG": "#100d0a",
        "INPUT_BG": "#1d1711", "LIGHT": "#b58a4d", "EDGE": "#8f6c3e",
        "TEXT": "#ead9b0", "MUTED": "#aa966e", "YELLOW": "#f3ca5e",
        "SHADOW": "#080604", "RED_TXT": "#e05b4f",
        "GREEN_TXT": "#73c94a",
    },
    "Stone": {
        "BG": "#17191a", "PANEL": "#34393a", "BTN": "#555d5b",
        "BTN_HOVER": "#707977", "BAR_BG": "#101212",
        "INPUT_BG": "#202425", "LIGHT": "#9aa39e", "EDGE": "#747d79",
        "TEXT": "#dde3df", "MUTED": "#adb6b1", "YELLOW": "#d8c99a",
        "SHADOW": "#090a0a", "RED_TXT": "#d66d62",
        "GREEN_TXT": "#77a967",
    },
    "Midnight": {
        "BG": "#10121a", "PANEL": "#242938", "BTN": "#3d465f",
        "BTN_HOVER": "#596783", "BAR_BG": "#090b10",
        "INPUT_BG": "#171b27", "LIGHT": "#7f8dab", "EDGE": "#626f8a",
        "TEXT": "#dbe3f3", "MUTED": "#9eabc5", "YELLOW": "#d9c56f",
        "SHADOW": "#07080d", "RED_TXT": "#d46b79",
        "GREEN_TXT": "#79bd91",
    },
}


def set_theme_palette(theme_name):
    palette = THEME_PRESETS.get(theme_name, THEME_PRESETS["Classic"])
    globals().update(palette)


def choose_pixel_font(root):
    installed = {family.casefold(): family for family in tkfont.families(root)}
    for candidate in ("Fixedsys", "Terminal", "Courier New"):
        family = installed.get(candidate.casefold())
        if family:
            return family
    return "Courier New"


def hp_color(fraction):
    """Bar colour like a health bar: green -> yellow -> red."""
    if fraction > 0.95:
        return "#00bc00"
    if fraction > 0.60:
        return "#50a150"
    if fraction > 0.30:
        return "#a1a100"
    if fraction > 0.08:
        return "#bf0000"
    if fraction > 0.03:
        return "#910000"
    return "#850c0c"


# Timed potions: name -> duration in minutes (data from tibiawiki.com.br).
# Edit freely: add new entries or change durations here.
CUSTOM = "Choose your potion"
CHOOSE_AMULET = "Choose your amulet"
CHOOSE_RING = "Choose your ring"
CHOOSE_IMBUEMENT = "Choose your imbuement"
MULTIPLE_IMBUEMENT = "Multiple imbuement"
CHOOSE_SOUND = "Choose your sound"
_POTION_MINUTES = [
    ("Berserk Potion", 10),
    ("Bullseye Potion", 10),
    ("Mastermind Potion", 10),
    ("Transcendence Potion", 10),
    ("Bestiary Betterment", 60),
    ("Charm Upgrade", 60),
    ("Strike Enhancement", 60),
    ("Wealth Duplex", 60),
    ("Death Amplification", 60),
    ("Earth Amplification", 60),
    ("Energy Amplification", 60),
    ("Fire Amplification", 60),
    ("Holy Amplification", 60),
    ("Ice Amplification", 60),
    ("Physical Amplification", 60),
    ("Death Resilience", 60),
    ("Earth Resilience", 60),
    ("Energy Resilience", 60),
    ("Fire Resilience", 60),
    ("Holy Resilience", 60),
    ("Ice Resilience", 60),
    ("Physical Resilience", 60),
]

_AMULET_MINUTES = [
    ("Collar of Blue Plasma", 30),
    ("Collar of Green Plasma", 30),
    ("Collar of Orange Plasma", 30),
    ("Collar of Red Plasma", 30),
    ("Enchanted Flamingo Amulet of Destruction", 180),
    ("Enchanted Flamingo Amulet of Nature", 180),
    ("Enchanted Flamingo Amulet of Precision", 180),
    ("Enchanted Flamingo Amulet of Valor", 180),
    ("Enchanted Merudri Brooch", 120),
    ("Enchanted Pendulet", 120),
    ("Enchanted Sleep Shawl", 60),
    ("Enchanted Swan Amulet of Balance", 180),
    ("Enchanted Theurgic Amulet", 120),
    ("Enchanted Turtle Amulet", 120),
    ("Enchanted Werewolf Amulet", 60),
]

_RING_MINUTES = [
    ("Axe Ring", 30),
    ("Charged Alicorn Ring", 180),
    ("Charged Arboreal Ring", 180),
    ("Charged Arcanomancer Sigil", 180),
    ("Charged Ethereal Ring", 180),
    ("Charged Spiritthorn Ring", 180),
    ("Club Ring", 30),
    ("Death Ring", 7.5),
    ("Dwarven Ring", 60),
    ("Enchanted Blister Ring", 60),
    ("Energy Ring", 10),
    ("Life Ring", 20),
    ("Power Ring", 30),
    ("Prismatic Ring", 60),
    ("Ring of Blue Plasma", 30),
    ("Ring of Green Plasma", 30),
    ("Ring of Healing", 7.5),
    ("Ring of Orange Plasma", 30),
    ("Ring of Red Plasma", 30),
    ("Ring of Souls", 120),
    ("Shapeshifter Ring", 600),
    ("Stealth Ring", 10),
    ("Sword Ring", 30),
    ("Time Ring", 10),
]

_IMBUEMENT_HOURS = [
    ("Bash", 20),
    ("Blockade", 20),
    ("Chop", 20),
    ("Cloud Fabric", 20),
    ("Demon Presence", 20),
    ("Dragon Hide", 20),
    ("Electrify", 20),
    ("Epiphany", 20),
    ("Featherweight", 20),
    ("Frost", 20),
    ("Lich Shroud", 20),
    ("Precision", 20),
    ("Punch", 20),
    ("Quara Scale", 20),
    ("Reap", 20),
    ("Scorch", 20),
    ("Slash", 20),
    ("Snake Skin", 20),
    ("Strike", 20),
    ("Swiftness", 20),
    ("Vampirism", 20),
    ("Venom", 20),
    ("Vibrancy", 20),
    ("Void", 20),
]


def fmt_minutes(m):
    return str(int(m)) if float(m).is_integer() else str(m)


# menu label -> minutes
POTIONS = {f"{name} ({fmt_minutes(m)} min)": m for name, m in _POTION_MINUTES}
# menu label -> plain potion name (used to find icons)
LABEL_TO_NAME = {f"{name} ({fmt_minutes(m)} min)": name for name, m in _POTION_MINUTES}
AMULETS = {f"{name} ({fmt_minutes(m)} min)": (name, m)
           for name, m in _AMULET_MINUTES}
RINGS = {f"{name} ({fmt_minutes(m)} min)": (name, m)
         for name, m in _RING_MINUTES}
IMBUEMENTS = {f"{name} ({hours} h)": (name, hours)
              for name, hours in _IMBUEMENT_HOURS}


# Generic colour-coded flask icons (drawn in code, 16x16 pixel art).
# Your own icons (GIF or PNG) are used instead when they are found in
# "images/potion icons". File names
# should contain the potion name, e.g. "Berserk Potion.gif".
ICON_FOLDERS = (os.path.join("images", "potion icons"),)
ICON_EXTS = (".gif", ".png")
ICON_SIZE = 32  # icons are shown at up to 32x32 px
FLASK_MAP = [
    "................",
    ".....KKKKKK.....",
    ".....KCCCCK.....",
    "......KGGK......",
    "......KGGK......",
    "......KGGK......",
    ".....KGGGGK.....",
    "....KGLLLLGK....",
    "...KGLLLLLLGK...",
    "...KGLHLLLLGK...",
    "...KGLHLLLLGK...",
    "...KGLLLLLLGK...",
    "...KGLLLLLLGK...",
    "....KGLLLLGK....",
    ".....KKKKKK.....",
    "................",
]
POTION_COLORS = {
    "Berserk Potion": "#c0392b",
    "Bullseye Potion": "#3fa34d",
    "Mastermind Potion": "#3b6fd6",
    "Transcendence Potion": "#8e44ad",
    "Bestiary Betterment": "#b9770e",
    "Charm Upgrade": "#e84393",
    "Strike Enhancement": "#e67e22",
    "Wealth Duplex": "#d4a73c",
}
ELEMENT_COLORS = {
    "Death": "#4a4a4a", "Earth": "#2e8b3a", "Energy": "#b05ad6",
    "Fire": "#e8481c", "Holy": "#f5e6a0", "Ice": "#6fd3f0",
    "Physical": "#a0a0a0",
}


def flask_colors(name):
    """(liquid colour, cork colour) for a potion name."""
    if name in POTION_COLORS:
        return POTION_COLORS[name], "#8b5a2b"
    element = name.split()[0]
    cork = "#c8c8c8" if name.endswith("Resilience") else "#8b5a2b"
    return ELEMENT_COLORS.get(element, "#888888"), cork


def norm(text):
    """'Berserk_Potion (1)' -> 'berserkpotion1' (for forgiving file matching)."""
    return "".join(ch for ch in text.lower() if ch.isalnum())


def find_icon_files(base, folders=ICON_FOLDERS):
    """normalised file name -> path, for every GIF/PNG in the icon folders."""
    files = {}
    for folder in folders:
        d = os.path.join(base, folder)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            stem, ext = os.path.splitext(fn)
            if ext.lower() in ICON_EXTS:
                files.setdefault(norm(stem), os.path.join(d, fn))
    return files


def match_icon(name, files):
    """Finds the file for a potion: exact name, name without 'Potion', or a
    file name that contains the potion name."""
    key = norm(name)
    if key in files:
        return files[key]
    short = norm(name.replace(" Potion", ""))
    if short in files:
        return files[short]
    hits = [p for k, p in files.items() if key in k]
    return hits[0] if len(hits) == 1 else None


def make_flask(liquid, cork):
    img = tk.PhotoImage(width=16, height=16)
    colors = {"K": "#1a1a1a", "C": cork, "G": "#9fb4c0", "H": "#ffffff", "L": liquid}
    for y, row in enumerate(FLASK_MAP):
        for x, ch in enumerate(row):
            if ch in colors:
                img.put(colors[ch], (x, y))
    return img


# ---------------------------------------------------------------- sound ----
def _make_wav(volume, freq=1000, dur=0.3, rate=44100):
    """Generates a short beep (sine wave) as WAV bytes; volume 0-100."""
    amp = 32767 * (max(0, min(100, volume)) / 100.0) ** 2  # quadratic curve
    n = int(rate * dur)
    fade = int(rate * 0.01)  # 10 ms fade in/out, no clicks
    frames = bytearray()
    for i in range(n):
        env = min(1.0, i / fade, (n - 1 - i) / fade) if fade else 1.0
        sample = int(amp * env * math.sin(2 * math.pi * freq * i / rate))
        frames += struct.pack("<h", sample)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(frames))
    return buf.getvalue()


SOUND_PRESETS = {
    "Tibia Bell": ((880, 0.12), (1175, 0.28)),
    "Magic Spell": ((523, 0.12), (784, 0.14), (1047, 0.28)),
    "War Horn": ((392, 0.35), (523, 0.35)),
    "Alarm": ((740, 0.16), (587, 0.16)),
    "Soft Ping": ((1047, 0.18),),
}
VOICE_SOUND = "Andy"
VOICE_WARNING_FILES = {
    "potion": {
        300: "potion_5_minutes.wav",
        10: "potion_10_seconds.wav",
    },
    "amulet": {
        300: "amulet_5_minutes.wav",
        10: "amulet_10_seconds.wav",
    },
    "ring": {
        300: "ring_5_minutes.wav",
        10: "ring_10_seconds.wav",
    },
    "imbuing": {
        300: "imbuing_5_minutes.wav",
        10: "imbuing_10_seconds.wav",
    },
}
VOICE_SOUND_FILES = {
    "potion": "potion_ended.wav",
    "amulet": "amulet_timer_ended.wav",
    "ring": "ring_timer_ended.wav",
    "imbuing": "imbuing_timer_ended.wav",
}
POTION_NO_FIVE_MINUTE_WARNING_SECONDS = 10 * 60
END_AFTER_MAX_SECONDS = 60 * 60
VOICE_PLAY_LOCK = threading.Lock()


def play_voice_warning(root, path, volume):
    if volume <= 0:
        return
    with wave.open(path, "rb") as source:
        params = source.getparams()
        if source.getcomptype() != "NONE" or source.getsampwidth() != 2:
            raise wave.Error(f"Unsupported voice warning format: {path}")
        frames = bytearray(source.readframes(source.getnframes()))

    gain = (max(0, min(100, volume)) / 100) ** 2
    for offset in range(0, len(frames), 2):
        sample = struct.unpack_from("<h", frames, offset)[0]
        struct.pack_into("<h", frames, offset, round(sample * gain))
    audio = io.BytesIO()
    with wave.open(audio, "wb") as output:
        output.setparams(params)
        output.writeframes(frames)
    data = audio.getvalue()

    def worker():
        try:
            with VOICE_PLAY_LOCK:
                if sys.platform.startswith("win"):
                    import winsound
                    winsound.PlaySound(data, winsound.SND_MEMORY)
                    return

                with tempfile.NamedTemporaryFile(
                        suffix=".wav", delete=False) as temp_audio:
                    temp_audio.write(data)
                    audio_path = temp_audio.name
                try:
                    if sys.platform == "darwin":
                        result = subprocess.run(
                            ["afplay", audio_path], check=False)
                        if result.returncode != 0:
                            raise RuntimeError(
                                "afplay could not play the voice warning.")
                    else:
                        for command in (["paplay", audio_path],
                                        ["aplay", "-q", audio_path]):
                            try:
                                result = subprocess.run(
                                    command, check=False,
                                    stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
                            except FileNotFoundError:
                                continue
                            if result.returncode == 0:
                                return
                            raise RuntimeError(
                                f"{command[0]} could not play the voice warning.")
                        raise RuntimeError(
                            "Install paplay or aplay to play voice warnings.")
                finally:
                    os.remove(audio_path)
        except (OSError, RuntimeError) as exc:
            root.after(
                0, lambda error=str(exc): messagebox.showerror(
                    "Voice warning error", error))

    threading.Thread(target=worker, daemon=True).start()


def _beep_once(volume, freq=1000, dur=0.3):
    if volume <= 0:
        time.sleep(dur)
        return
    data = _make_wav(volume, freq, dur)
    if sys.platform.startswith("win"):
        import winsound
        winsound.PlaySound(data, winsound.SND_MEMORY)
        return
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(data)
        path = f.name
    try:
        if sys.platform == "darwin":
            subprocess.run(["afplay", path], check=False)
        else:
            for cmd in (["paplay", path], ["aplay", "-q", path]):
                try:
                    if subprocess.run(cmd, check=False,
                                      stdout=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL).returncode == 0:
                        return
                except FileNotFoundError:
                    continue
            sys.stdout.write("\a")
            sys.stdout.flush()
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def play_sound(times=3, volume=70, sound="Tibia Bell"):
    """Plays the sound in a separate thread so the window does not freeze."""
    notes = SOUND_PRESETS[sound]

    def worker():
        for _ in range(times):
            for freq, dur in notes:
                try:
                    _beep_once(volume, freq, dur)
                except Exception:
                    pass
                time.sleep(0.08)
    threading.Thread(target=worker, daemon=True).start()


def fmt(seconds):
    seconds = max(0, int(round(seconds)))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def read_duration_fields(hours, minutes, seconds):
    hours_value = int(hours.get())
    minutes_value = int(minutes.get())
    seconds_value = int(seconds.get())
    if hours_value < 0 or not 0 <= minutes_value <= 59 or not 0 <= seconds_value <= 59:
        raise ValueError("Hours must be non-negative; minutes and seconds must be between 0 and 59.")
    return hours_value * 3600 + minutes_value * 60 + seconds_value


def set_duration_fields(total_seconds, hours, minutes, seconds):
    hours_value, remainder = divmod(int(total_seconds), 3600)
    minutes_value, seconds_value = divmod(remainder, 60)
    hours.set(str(hours_value))
    minutes.set(str(minutes_value))
    seconds.set(str(seconds_value))


# ------------------------------------------------------------- widgets ----
class BevelButton(tk.Label):
    """Pixel-era client button that is pressed in when clicked."""

    def __init__(self, master, text, command, fg=TEXT):
        super().__init__(master, text=text, bg=BTN, fg=fg,
                         font=(FONT, 9, "bold"), bd=3, relief="raised",
                         padx=10, pady=4, cursor="hand2")
        self.command = command
        self.bind("<ButtonPress-1>", lambda e: self.configure(relief="sunken"))
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<Enter>", lambda e: self.configure(bg=BTN_HOVER))
        self.bind("<Leave>", lambda e: self.configure(bg=BTN, relief="raised"))

    def _release(self, event):
        self.configure(relief="raised")
        if 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self.command()

    def restyle(self, text, fg):
        self.configure(text=text, fg=fg)


class VolumeSlider(tk.Canvas):
    """0-100 slider in client style: inset track and grey knob."""

    def __init__(self, master, variable, width=150, command=None):
        super().__init__(master, width=width, height=22, bg=PANEL,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.var = variable
        self.w = width
        self.height = 22
        self.base_width = width
        self.pad = 8
        self.scale = 1.0
        self.command = command
        self.bind("<Button-1>", self._set)
        self.bind("<B1-Motion>", self._set)
        self.draw()

    def set_scale(self, scale):
        self.scale = scale
        self.w = max(1, round(self.base_width * scale))
        self.height = max(1, round(22 * scale))
        self.pad = max(1, round(8 * scale))
        self.configure(width=self.w, height=self.height)
        self.draw()

    def _set(self, event):
        usable = self.w - 2 * self.pad
        if usable <= 0:
            return
        value = max(0, min(100, round((event.x - self.pad) / usable * 100)))
        self.var.set(value)
        self.draw()
        if self.command:
            self.command(value)

    def draw(self):
        self.delete("all")
        v = self.var.get()
        x = self.pad + (self.w - 2 * self.pad) * v / 100
        top = round(8 * self.scale)
        bottom = round(14 * self.scale)
        self.create_rectangle(self.pad, top, self.w - self.pad, bottom,
                              fill=BAR_BG, outline=LIGHT)
        if v > 0:
            self.create_rectangle(
                self.pad + 1, top + 1, x, bottom - 1,
                fill=YELLOW, outline="")
        knob_radius = max(1, round(5 * self.scale))
        knob_top = round(2 * self.scale)
        knob_bottom = self.height - knob_top
        self.create_rectangle(
            x - knob_radius, knob_top, x + knob_radius, knob_bottom,
            fill="#8c8c8c", outline="#1a1a1a")
        line_offset = max(1, round(4 * self.scale))
        line_top = max(1, round(3 * self.scale))
        self.create_line(
            x - line_offset, line_top, x + line_offset, line_top,
            fill="#d0d0d0")
        self.create_line(
            x - line_offset, line_top, x - line_offset,
            self.height - line_top, fill="#d0d0d0")


class PixelScrollbar(tk.Canvas):
    """A bronze, pixel-styled vertical scrollbar."""

    def __init__(self, master, command, width=16):
        super().__init__(
            master, width=width, height=1, bg=PANEL,
            highlightthickness=0, bd=0, cursor="hand2")
        self.command = command
        self.first = 0.0
        self.last = 1.0
        self.drag_offset = None
        self.bind("<Configure>", self._draw)
        self.bind("<Button-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<MouseWheel>", self._on_mousewheel)

    def set(self, first, last):
        self.first = float(first)
        self.last = float(last)
        self._draw()

    def _thumb_bounds(self):
        track_top = 3
        track_bottom = max(track_top + 1, self.winfo_height() - 3)
        track_height = track_bottom - track_top
        visible_fraction = max(0.0, min(1.0, self.last - self.first))
        thumb_height = min(
            track_height, max(24, round(track_height * visible_fraction)))
        travel = track_height - thumb_height
        scroll_range = 1.0 - visible_fraction
        position = self.first / scroll_range if scroll_range else 0.0
        thumb_top = track_top + round(travel * max(0.0, min(1.0, position)))
        return thumb_top, thumb_top + thumb_height

    def _draw(self, _event=None):
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1 or height <= 1:
            return
        self.create_rectangle(
            1, 1, width - 2, height - 2,
            fill=PANEL, outline=EDGE)
        self.create_rectangle(
            4, 3, width - 5, height - 4,
            fill=BAR_BG, outline=SHADOW)
        top, bottom = self._thumb_bounds()
        self.create_rectangle(
            3, top, width - 4, bottom,
            fill=BTN, outline=SHADOW)
        self.create_line(
            4, top + 1, width - 5, top + 1, fill=LIGHT)
        self.create_line(
            4, top + 1, 4, max(top + 1, bottom - 1), fill=LIGHT)
        self.create_line(
            4, bottom - 1, width - 5, bottom - 1, fill=SHADOW)
        center = (top + bottom) // 2
        self.create_line(6, center - 2, width - 7, center - 2, fill=EDGE)
        self.create_line(6, center, width - 7, center, fill=LIGHT)
        self.create_line(6, center + 2, width - 7, center + 2, fill=EDGE)

    def _on_press(self, event):
        top, bottom = self._thumb_bounds()
        if top <= event.y <= bottom:
            self.drag_offset = event.y - top
        else:
            direction = -1 if event.y < top else 1
            self.command("scroll", direction, "pages")
        return "break"

    def _on_drag(self, event):
        if self.drag_offset is None:
            return "break"
        top, bottom = self._thumb_bounds()
        track_top = 3
        track_bottom = max(track_top + 1, self.winfo_height() - 3)
        travel = track_bottom - track_top - (bottom - top)
        if travel > 0:
            visible_fraction = max(
                0.0, min(1.0, self.last - self.first))
            position = (
                (event.y - self.drag_offset - track_top) / travel
                * (1.0 - visible_fraction))
            self.command("moveto", max(0.0, min(1.0, position)))
        return "break"

    def _on_release(self, _event):
        self.drag_offset = None

    def _on_mousewheel(self, event):
        if event.delta:
            units = max(1, abs(event.delta) // 120)
            direction = -1 if event.delta > 0 else 1
            self.command("scroll", direction * units, "units")
        return "break"


def make_spin(parent, var, from_, to, inc, width=7):
    return tk.Spinbox(parent, from_=from_, to=to, increment=inc,
                      textvariable=var, width=width, justify="center",
                      font=(FONT, 10, "bold"), bg=INPUT_BG, fg=YELLOW,
                      insertbackground=YELLOW, buttonbackground=BTN,
                      relief="sunken", bd=2, highlightthickness=0)


def inset(parent, **kw):
    return tk.Frame(
        parent, bg=kw.pop("bg", PANEL), bd=2, relief="sunken",
        highlightthickness=1, highlightbackground=EDGE, highlightcolor=EDGE,
        **kw)


def section_header(parent, text):
    tk.Label(
        parent, text=text, bg=BTN, fg=YELLOW, font=(FONT, 11, "bold"),
        bd=2, relief="raised", padx=6, pady=3,
    ).pack(fill="x", pady=(0, 5))


# ----------------------------------------------------------- application --
class TimerApp:
    BAR_W = 230
    BAR_H = 16

    def __init__(self, root):
        global FONT
        FONT = choose_pixel_font(root)
        self.root = root
        self.saved_settings = self._load_settings()
        self.theme_var = tk.StringVar(
            value=self.saved_settings.get("theme", "Classic"))
        self.active_theme = self.theme_var.get()
        set_theme_palette(self.theme_var.get())
        root.title("Timer Tibia")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.base_tk_scaling = float(root.tk.call("tk", "scaling"))
        self._set_size_metrics(APP_SIZE_SCALES["Small"])
        root.tk.call(
            "tk", "scaling", self.base_tk_scaling * self.ui_scale)
        self.logo = None
        self.set_icon()
        self.potion_icons = self.load_potion_icons()
        self.amulet_icons = self.load_amulet_icons()
        self.ring_icons = self.load_ring_icons()
        self.imbuing_icons = self.load_imbuing_icons()

        self.running = False
        self.start_time = 0.0
        self.interval_s = 0
        self.fired = 0
        self.voice_warning_fired = {
            timer: {threshold: True for threshold in clips}
            for timer, clips in VOICE_WARNING_FILES.items()
        }
        self.amulet_running = False
        self.amulet_end_time = 0.0
        self.amulet_total_s = 0
        self.amulet_preset_s = 0
        self.amulet_fired = 0
        self.amulet_signal_limit = 1
        self.amulet_hours_var = tk.StringVar(value="0")
        self.amulet_remaining_var = tk.StringVar(value="0")
        self.amulet_seconds_var = tk.StringVar(value="0")
        self.amulet_var = tk.StringVar(value=CHOOSE_AMULET)
        self.ring_running = False
        self.ring_end_time = 0.0
        self.ring_total_s = 0
        self.ring_preset_s = 0
        self.ring_fired = 0
        self.ring_signal_limit = 1
        self.ring_hours_var = tk.StringVar(value="0")
        self.ring_remaining_var = tk.StringVar(value="0")
        self.ring_seconds_var = tk.StringVar(value="0")
        self.ring_var = tk.StringVar(value=CHOOSE_RING)
        self.imbuing_timers = []
        self.imbuing_group_alerts = {}

        self.interval_hours_var = tk.StringVar(value="0")
        self.interval_var = tk.StringVar(value="0")
        self.interval_seconds_var = tk.StringVar(value="0")
        self.signal_limit_var = tk.StringVar(value="1")
        self.volume_var = tk.IntVar(value=70)
        self.sound_var = tk.StringVar(
            value=self.saved_settings.get("potion", CHOOSE_SOUND))
        self.amulet_sound_var = tk.StringVar(
            value=CHOOSE_SOUND)
        self.ring_sound_var = tk.StringVar(
            value=CHOOSE_SOUND)
        self.imbuing_sound_var = tk.StringVar(
            value=CHOOSE_SOUND)
        self.show_welcome_popup_var = tk.BooleanVar(
            value=self.saved_settings.get("show_welcome_popup", True))
        self.potion_custom_edited = False
        self._setting = False  # True while a potion fills in the fields

        outer = tk.Frame(root, bg=BG, bd=3, relief="raised", padx=8, pady=8)
        outer.pack()

        # --- header
        head = inset(outer)
        head.pack(fill="x")
        if self.logo:
            tk.Label(head, image=self.logo, bg=PANEL).pack(side="left", padx=8, pady=6)
        subtitle = "Potion, gear and imbuement timers"
        self.subtitle_text = subtitle
        subtitle_width = tkfont.Font(
            root=root, family=FONT, size=8).measure(subtitle)
        self.title_canvas = tk.Canvas(
            head,
            width=max(self.title_canvas_min_width,
                      subtitle_width + round(4 * self.ui_scale)),
            height=self.title_canvas_height,
            bg=PANEL, highlightthickness=0)
        self.title_canvas.pack(side="left", padx=(4, 8))
        self.title_shadow = self.title_canvas.create_text(
            round(2 * self.ui_scale), round(18 * self.ui_scale),
            text="Timer Tibia", anchor="w", fill=SHADOW,
            font=(FONT, 17, "bold"))
        self.title_text = self.title_canvas.create_text(
            0, round(16 * self.ui_scale), text="Timer Tibia",
            anchor="w", fill=YELLOW, font=(FONT, 17, "bold"))
        self.title_subtitle = self.title_canvas.create_text(
            round(self.ui_scale), round(37 * self.ui_scale),
            text=subtitle, anchor="w", fill=MUTED, font=(FONT, 8))
        header_actions = tk.Frame(head, bg=PANEL)
        header_actions.pack(side="right", padx=(8, 4), pady=6)
        BevelButton(
            header_actions, "How to use", self._show_how_to_use, fg=YELLOW
        ).pack(side="left", padx=(0, 5))
        tk.Label(
            header_actions, text="Theme", bg=PANEL, fg=TEXT,
            font=(FONT, 9)).pack(side="left", padx=(0, 5))
        theme_option = tk.OptionMenu(
            header_actions, self.theme_var, *THEME_PRESETS,
            command=self.apply_theme)
        theme_option.config(
            bg=BTN, fg=TEXT, activebackground=BTN_HOVER,
            activeforeground=YELLOW, relief="raised", bd=2,
            highlightthickness=0, font=(FONT, 8, "bold"),
            width=max(map(len, THEME_PRESETS)), cursor="hand2")
        theme_option["menu"].config(
            bg=PANEL, fg=TEXT, activebackground=BTN,
            activeforeground=YELLOW, font=(FONT, 8), bd=1)
        theme_option.pack(side="left")

        columns = tk.Frame(outer, bg=BG)
        columns.pack(fill="x", pady=(6, 0))
        columns.columnconfigure(0, weight=1, uniform="timer-cards")
        columns.columnconfigure(1, weight=1, uniform="timer-cards")
        left_column = tk.Frame(columns, bg=BG)
        left_column.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        right_column = tk.Frame(columns, bg=BG)
        right_column.grid(row=0, column=1, sticky="nsew", padx=(4, 0))

        # --- potion timer
        potion_card = inset(left_column, padx=8, pady=6)
        self.potion_card = potion_card
        potion_card.pack(fill="x")
        section_header(potion_card, "Potion Timer")

        selection = tk.Frame(potion_card, bg=PANEL)
        selection.pack(fill="x")
        tk.Label(selection, text="Potion", bg=PANEL, fg=TEXT,
                 font=(FONT, 9)).pack(side="left")
        self.potion_var = tk.StringVar(value=CUSTOM)
        self.potion_icon_lbl = tk.Label(
            selection, bg=PANEL, image=self.potion_icons[CUSTOM])
        self.potion_icon_lbl.pack(side="left", padx=(8, 5))
        opt = tk.OptionMenu(selection, self.potion_var, CUSTOM, *POTIONS.keys(),
                            command=self.on_potion)
        opt.config(bg=BTN, fg=TEXT, activebackground=BTN_HOVER,
                   activeforeground=YELLOW, relief="raised", bd=2,
                   highlightthickness=0, font=(FONT, 8, "bold"),
                   width=max(map(len, [CUSTOM] + list(POTIONS))),
                   anchor="w", cursor="hand2")
        menu = opt["menu"]
        menu.config(bg=PANEL, fg=TEXT, activebackground=BTN,
                    activeforeground=YELLOW, font=(FONT, 8), bd=1)
        for i, lab in enumerate([CUSTOM] + list(POTIONS)):  # icon in every menu row
            menu.entryconfigure(i, image=self.potion_icons[lab], compound="left",
                                columnbreak=1 if i == 12 else 0)  # two columns
        menu.add_command(label="", image=self.potion_icons[CUSTOM],
                         compound="left", state="disabled", background=PANEL,
                         foreground=PANEL, activebackground=PANEL,
                         activeforeground=PANEL)
        opt.pack(side="left", padx=(5, 0))
        self.potion_var.trace_add("write", self.update_potion_icon)

        self.potion_end_after_frame = self._build_time_fields(
            potion_card, "Signal every", self.interval_hours_var,
            self.interval_var, self.interval_seconds_var,
            self.signal_limit_var)
        self._update_end_after_visibility(
            self.potion_end_after_frame, self.signal_limit_var, 0,
            hide_at_max=True)

        self._build_sound_row(potion_card, self.sound_var, "potion")
        self.clock = tk.Label(
            potion_card, text="--:--:--", bg=PANEL, fg=YELLOW,
            font=(FONT, 18, "bold"))
        self.clock.pack(pady=(5, 0))
        self.potion_status = tk.Label(
            potion_card, text="Choose a potion or enter a custom interval",
            bg=PANEL, fg=MUTED, font=(FONT, 8), wraplength=320,
            justify="center")
        self.potion_status.pack(pady=(2, 0))
        self.hp, self.hp_fill = self._make_bar(potion_card)

        # --- buttons
        btns = tk.Frame(potion_card, bg=PANEL)
        btns.pack(side="bottom", fill="x", pady=(5, 0))
        self.start_btn = BevelButton(
            btns, "Start potion timer", self.toggle, fg=GREEN_TXT)
        self.start_btn.pack(fill="x")

        self._build_amulet_timer(left_column)
        self._build_ring_timer(right_column)
        self._build_imbuing_timer(right_column)
        self._build_volume_section(outer)
        footer = tk.Frame(outer, bg=BG)
        footer.pack(fill="x", pady=(6, 0))
        tk.Label(
            footer, text="Powered by Macduff © 2026",
            bg=BG, fg=MUTED, font=(FONT, 8),
        ).pack(side="left")
        tk.Label(
            footer, text=f"Version {APP_VERSION}",
            bg=BG, fg=MUTED, font=(FONT, 8),
        ).pack(side="right")
        self.timer_cards = (
            self.potion_card, self.amulet_card,
            self.ring_card, self.imbuing_card)
        root.after_idle(self._equalize_timer_cards)
        self.reset_display()
        self.interval_hours_var.trace_add("write", self.on_manual_edit)
        self.interval_var.trace_add("write", self.on_manual_edit)
        self.interval_seconds_var.trace_add("write", self.on_manual_edit)
        root.after(100, self.set_taskbar_icon)
        root.bind("<Destroy>", self.release_taskbar_icon, add="+")
        self.sound_var.trace_add("write", self._save_settings)
        self.theme_var.trace_add("write", self._save_settings)
        root.after_idle(self._center_window)
        root.after(100, self._center_window)
        root.after(500, self._center_window)
        root.after_idle(self._show_welcome_popup)

    def _center_window(self):
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        width = max(
            self.root.winfo_width(),
            self.root.winfo_reqwidth())
        height = max(
            self.root.winfo_height(),
            self.root.winfo_reqheight())
        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _replace_widget_palette(self, widget, old_palette, new_palette):
        color_map = {}
        for palette in THEME_PRESETS.values():
            for name, color in palette.items():
                color_map[color.casefold()] = new_palette[name]
        options = (
            "background", "foreground", "activebackground",
            "activeforeground", "highlightbackground", "highlightcolor",
            "selectcolor", "disabledforeground", "insertbackground")
        for option in options:
            try:
                value = widget.cget(option)
            except tk.TclError:
                continue
            replacement = color_map.get(value.casefold()) if isinstance(value, str) else None
            if replacement:
                try:
                    widget.configure(**{option: replacement})
                except tk.TclError:
                    pass

        if isinstance(widget, tk.OptionMenu):
            try:
                menu = widget["menu"]
                for option in (
                        "background", "foreground",
                        "activebackground", "activeforeground",
                        "disabledforeground"):
                    value = menu.cget(option)
                    replacement = (
                        color_map.get(value.casefold())
                        if isinstance(value, str) else None)
                    if replacement:
                        menu.configure(**{option: replacement})
            except tk.TclError:
                pass

        if isinstance(widget, tk.Canvas):
            for item in widget.find_all():
                for option in ("fill", "outline", "foreground"):
                    try:
                        value = widget.itemcget(item, option)
                    except tk.TclError:
                        continue
                    replacement = (
                        color_map.get(value.casefold())
                        if isinstance(value, str) else None)
                    if replacement:
                        widget.itemconfigure(item, **{option: replacement})

    def _apply_palette_to_tree(self, widget, old_palette, new_palette):
        self._replace_widget_palette(widget, old_palette, new_palette)
        for child in widget.winfo_children():
            self._apply_palette_to_tree(child, old_palette, new_palette)

    def apply_theme(self, theme_name):
        if theme_name not in THEME_PRESETS:
            return
        old_palette = THEME_PRESETS[self.active_theme]
        new_palette = THEME_PRESETS[theme_name]
        set_theme_palette(theme_name)
        self.active_theme = theme_name
        self.root.configure(bg=BG)
        self._apply_palette_to_tree(
            self.root, old_palette, new_palette)
        for popup in self.root.winfo_children():
            if isinstance(popup, tk.Toplevel):
                self._apply_palette_to_tree(
                    popup, old_palette, new_palette)
        self.root.update_idletasks()
        self.root.after_idle(self._equalize_timer_cards)

    def _copy_email(self, mail_label):
        email = "bartekmcdf@gmail.com"
        self.root.clipboard_clear()
        self.root.clipboard_append(email)
        mail_label.config(text="Copied to clipboard")
        self.root.after(1800, lambda: mail_label.config(text=email))

    def _show_how_to_use(self):
        popup = tk.Toplevel(self.root)
        popup.title("How to use")
        popup.configure(bg=BG)
        popup.resizable(False, False)
        popup.transient(self.root)
        popup.grab_set()

        frame = tk.Frame(
            popup, bg=PANEL, bd=3, relief="ridge",
            padx=round(16 * self.ui_scale),
            pady=round(14 * self.ui_scale))
        frame.pack(fill="both", expand=True)
        tk.Label(
            frame, text="How to use", bg=PANEL, fg=YELLOW,
            font=(FONT, 12, "bold"),
        ).pack(pady=(0, round(10 * self.ui_scale)))

        instructions = (
            "Potion: choose a potion or enter a custom interval, then start "
            "the potion timer. End after controls how many intervals are run.\n\n"
            "Amulet and Ring: choose a preset or enter remaining time, then "
            "start the timer. Editing time while running adjusts the countdown "
            "automatically.\n\n"
            "Imbuing: add an imbuement, select its duration, and start it. "
            "Use Add imbuement for several timers and Start all imbement timers "
            "to start all of them. The global Start all timers button starts "
            "every configured timer.\n\n"
            "Reset all presets stops all timers, resets their values and sound "
            "choices, and removes every Imbuing row."
        )
        tk.Label(
            frame, text=instructions, bg=PANEL, fg=TEXT,
            font=(FONT, 9), justify="left",
            wraplength=round(440 * self.ui_scale),
            anchor="w",
        ).pack(fill="x", pady=(0, round(10 * self.ui_scale)))

        BevelButton(frame, "Close", popup.destroy, fg=GREEN_TXT).pack(
            fill="x", padx=round(130 * self.ui_scale))

        popup.update_idletasks()
        screen_width = popup.winfo_screenwidth()
        screen_height = popup.winfo_screenheight()
        x = max(0, (screen_width - popup.winfo_width()) // 2)
        y = max(0, (screen_height - popup.winfo_height()) // 2)
        popup.geometry(f"+{x}+{y}")

    def _show_welcome_popup(self):
        if not self.show_welcome_popup_var.get():
            return

        popup = tk.Toplevel(self.root)
        popup.title("Welcome")
        popup.configure(bg=BG)
        popup.resizable(False, False)
        popup.transient(self.root)
        popup.grab_set()

        frame = tk.Frame(
            popup, bg=PANEL, bd=3, relief="ridge",
            padx=round(16 * self.ui_scale),
            pady=round(14 * self.ui_scale))
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame, text="Thank you for using Tibia Timer!",
            bg=PANEL, fg=YELLOW, font=(FONT, 12, "bold"),
            justify="center", wraplength=round(420 * self.ui_scale),
        ).pack(pady=(0, round(10 * self.ui_scale)))
        tk.Label(
            frame, text="I hope it will be useful for you!",
            bg=PANEL, fg=TEXT, font=(FONT, 10),
            justify="center", wraplength=round(420 * self.ui_scale),
        ).pack(pady=(0, round(10 * self.ui_scale)))
        tk.Label(
            frame,
            text=("Important: this application is not a bot and is not "
                  "directly connected to the game client. It does not perform "
                  "any actions in Tibia, so you do not need to worry about "
                  "being banned."),
            bg=PANEL, fg=YELLOW, font=(FONT, 9, "bold"),
            justify="center", wraplength=round(420 * self.ui_scale),
        ).pack(pady=(0, round(10 * self.ui_scale)))
        tk.Label(
            frame,
            text=("If you have suggestions, ideas for improvements, "
                  "or encounter a problem, please contact me:"),
            bg=PANEL, fg=TEXT, font=(FONT, 9),
            justify="center", wraplength=round(420 * self.ui_scale),
        ).pack(pady=(0, round(10 * self.ui_scale)))

        contacts = tk.Frame(frame, bg=PANEL)
        contacts.pack(pady=(0, round(10 * self.ui_scale)))
        tk.Label(
            contacts, text="In Tibia: ", bg=PANEL, fg=MUTED,
            font=(FONT, 9), justify="left",
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            contacts, text="Monsieur Macduff", bg=PANEL, fg=YELLOW,
            font=(FONT, 9, "bold"), justify="left",
        ).grid(row=0, column=1, sticky="w")
        tk.Label(
            contacts, text="Mail: ", bg=PANEL, fg=MUTED,
            font=(FONT, 9), justify="left",
        ).grid(row=1, column=0, sticky="w")
        mail = tk.Label(
            contacts, text="bartekmcdf@gmail.com", bg=PANEL, fg=YELLOW,
            font=(FONT, 9, "underline"), justify="left", cursor="hand2")
        mail.grid(row=1, column=1, sticky="w")
        mail.bind(
            "<Button-1>",
            lambda _event: self._copy_email(mail))
        tk.Label(
            contacts, text="Discord: ", bg=PANEL, fg=MUTED,
            font=(FONT, 9), justify="left",
        ).grid(row=2, column=0, sticky="w")
        tk.Label(
            contacts, text="macduff_1992", bg=PANEL, fg=YELLOW,
            font=(FONT, 9, "bold"), justify="left",
        ).grid(row=2, column=1, sticky="w")

        check = tk.Checkbutton(
            frame, text="Do not show this again",
            variable=self.show_welcome_popup_var,
            onvalue=False, offvalue=True,
            command=self._save_settings,
            bg=PANEL, fg=TEXT,
            selectcolor=INPUT_BG, activebackground=PANEL,
            activeforeground=YELLOW, highlightthickness=0,
            font=(FONT, 9))
        check.pack(pady=(0, round(8 * self.ui_scale)))

        BevelButton(frame, "OK", popup.destroy, fg=GREEN_TXT).pack(
            fill="x", padx=round(80 * self.ui_scale))

        popup.update_idletasks()
        screen_width = popup.winfo_screenwidth()
        screen_height = popup.winfo_screenheight()
        x = max(0, (screen_width - popup.winfo_width()) // 2)
        y = max(0, (screen_height - popup.winfo_height()) // 2)
        popup.geometry(f"+{x}+{y}")

    def _set_size_metrics(self, scale):
        self.ui_scale = scale
        self.BAR_W = max(1, round(TimerApp.BAR_W * scale))
        self.BAR_H = max(1, round(TimerApp.BAR_H * scale))
        self.title_canvas_height = max(1, round(46 * scale))
        self.title_canvas_min_width = max(1, round(230 * scale))
        self.imbuing_view_height = max(1, round(270 * scale))
        self.scrollbar_width = max(1, round(16 * scale))
        self.volume_slider_width = max(1, round(110 * scale))

    def _progress_bars(self):
        bars = [
            (self.hp, self.hp_fill),
            (self.amulet_bar, self.amulet_bar_fill),
            (self.ring_bar, self.ring_bar_fill),
        ]
        bars.extend(
            (timer["bar"], timer["bar_fill"])
            for timer in self.imbuing_timers)
        return bars

    def _equalize_timer_cards(self):
        for card in self.timer_cards:
            card.pack_propagate(True)
            card.configure(width=0, height=0)
        self.root.update_idletasks()
        width = max(card.winfo_reqwidth() for card in self.timer_cards)
        height = max(card.winfo_reqheight() for card in self.timer_cards)
        for card in self.timer_cards:
            card.pack_propagate(False)
            card.configure(width=width, height=height)

    def reset_all_presets(self):
        if not messagebox.askyesno(
                "Reset all presets",
                "Stop all timers, clear their presets and times, reset sound choices, and remove all Imbuing rows?",
                parent=self.root):
            return
        self.potion_var.set(CUSTOM)
        self.reset_potion_timer()
        self.amulet_var.set(CHOOSE_AMULET)
        self.reset_amulet_timer()
        self.ring_var.set(CHOOSE_RING)
        self.reset_ring_timer()
        self.sound_var.set(CHOOSE_SOUND)
        for timer in tuple(self.imbuing_timers):
            self.remove_imbuing_timer(timer)

    def _settings_path(self):
        config_dir = os.environ.get("APPDATA")
        if not config_dir:
            config_dir = os.path.join(os.path.expanduser("~"), ".config")
        return os.path.join(config_dir, "Tibia Timer", "settings.json")

    def _sound_setting_options(self):
        sound_options = set(SOUND_PRESETS) | {CHOOSE_SOUND}
        return {
            "potion": sound_options,
        }

    def _load_settings(self):
        path = self._settings_path()
        try:
            with open(path, "r", encoding="utf-8-sig") as settings_file:
                saved = json.load(settings_file)
        except FileNotFoundError:
            return {}
        except (OSError, json.JSONDecodeError) as exc:
            messagebox.showwarning(
                "Application settings",
                f"Could not load saved application settings:\n{exc}",
                parent=self.root)
            return {}
        if not isinstance(saved, dict):
            messagebox.showwarning(
                "Application settings",
                "Saved application settings are invalid; using defaults.",
                parent=self.root)
            return {}

        valid = {}
        invalid = []
        for timer, options in self._sound_setting_options().items():
            sound = saved.get(timer, CHOOSE_SOUND)
            if isinstance(sound, str) and sound in options:
                valid[timer] = sound
            elif sound == VOICE_SOUND:
                valid[timer] = CHOOSE_SOUND
            elif timer in saved:
                invalid.append(timer)
        show_welcome = saved.get("show_welcome_popup", True)
        if isinstance(show_welcome, bool):
            valid["show_welcome_popup"] = show_welcome
        elif "show_welcome_popup" in saved:
            invalid.append("welcome popup setting")
        theme = saved.get("theme", "Classic")
        if theme == "Tibia":
            theme = "Classic"
        if isinstance(theme, str) and theme in THEME_PRESETS:
            valid["theme"] = theme
        elif "theme" in saved:
            invalid.append("theme")
        if invalid:
            messagebox.showwarning(
                "Application settings",
                "Some saved settings are invalid and were ignored.",
                parent=self.root)
        return valid

    def _save_settings(self, *_):
        settings = {
            name: variable.get()
            for name, variable in (
                ("potion", self.sound_var),
                ("show_welcome_popup", self.show_welcome_popup_var),
                ("theme", self.theme_var),
            )
        }
        directory = os.path.dirname(self._settings_path())
        temp_path = None
        try:
            os.makedirs(directory, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", dir=directory,
                    prefix="settings-", suffix=".tmp",
                    delete=False) as settings_file:
                temp_path = settings_file.name
                json.dump(settings, settings_file, indent=2)
            os.replace(temp_path, self._settings_path())
        except OSError as exc:
            if temp_path is not None:
                try:
                    os.remove(temp_path)
                except FileNotFoundError:
                    pass
                except OSError:
                    pass
            messagebox.showwarning(
                "Application settings",
                f"Could not save application settings:\n{exc}",
                parent=self.root)

    def _reset_voice_warning_state(self, timer, duration, fired_state=None):
        skip_five_minute_potion_warning = (
            timer == "potion"
            and duration == POTION_NO_FIVE_MINUTE_WARNING_SECONDS)
        state = {
            threshold: (
                duration <= threshold
                or (skip_five_minute_potion_warning and threshold == 300))
            for threshold in VOICE_WARNING_FILES[timer]
        }
        if fired_state is None:
            self.voice_warning_fired[timer] = state
        else:
            fired_state.clear()
            fired_state.update(state)

    def _check_voice_warnings(self, timer, remaining, fired_state=None):
        fired = (self.voice_warning_fired[timer]
                 if fired_state is None else fired_state)
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        for threshold, filename in sorted(
                VOICE_WARNING_FILES[timer].items(), reverse=True):
            if not fired[threshold] and remaining <= threshold:
                fired[threshold] = True
                path = os.path.join(base, "sounds", "voice", filename)
                play_voice_warning(self.root, path, self.volume_var.get())

    def _check_final_cycle_voice_warnings(self, timer, remaining):
        signal_limit = getattr(self, f"{timer}_signal_limit")
        fired = getattr(self, f"{timer}_fired")
        if signal_limit > 0 and fired + 1 >= signal_limit:
            self._check_voice_warnings(timer, remaining)

    def _build_time_fields(
            self, card, label, hours, minutes, seconds, limit_var=None):
        remaining = tk.Frame(card, bg=PANEL)
        remaining.pack(fill="x", pady=(5, 0))
        heading = tk.Frame(remaining, bg=PANEL)
        heading.pack(fill="x")
        tk.Label(heading, text=label, bg=PANEL, fg=TEXT,
                 font=(FONT, 9)).pack(side="left")
        limit_frame = None
        if limit_var is not None:
            limit_frame = tk.Frame(heading, bg=PANEL)
            limit_frame.pack(side="right")
            tk.Label(limit_frame, text="End after", bg=PANEL, fg=TEXT,
                     font=(FONT, 8)).pack(side="left", padx=(0, 4))
            make_spin(
                limit_frame, limit_var, 0, 999, 1, width=4).pack(side="left")
            limit_hint = tk.Label(
                limit_frame, text="0 = unlimited", bg=PANEL, fg=MUTED,
                font=(FONT, 8))
            limit_hint.pack(side="left", padx=(4, 0))
            limit_frame.limit_hint = limit_hint
        controls = tk.Frame(remaining, bg=PANEL)
        controls.pack(fill="x")
        make_spin(controls, hours, 0, 9999, 1, width=5).pack(side="left")
        tk.Label(controls, text="hr", bg=PANEL, fg=TEXT,
                 font=(FONT, 8)).pack(side="left", padx=(3, 6))
        make_spin(controls, minutes, 0, 59, 1, width=5).pack(side="left")
        tk.Label(controls, text="min", bg=PANEL, fg=TEXT,
                 font=(FONT, 8)).pack(side="left", padx=(3, 6))
        make_spin(controls, seconds, 0, 59, 1, width=5).pack(side="left")
        tk.Label(controls, text="sec", bg=PANEL, fg=TEXT,
                 font=(FONT, 8)).pack(side="left", padx=(3, 5))
        return limit_frame

    def _update_end_after_visibility(
            self, frame, limit_var, duration, default_limit=1,
            hide_at_max=False):
        if frame is None:
            return
        should_show = 0 < duration <= END_AFTER_MAX_SECONDS
        if hide_at_max and duration == END_AFTER_MAX_SECONDS:
            should_show = False
        limit_hint = getattr(frame, "limit_hint", None)
        if limit_hint is not None and should_show:
            interval = self._format_end_after_interval(duration)
            limit_hint.config(text=f"1 = {interval}  •  0 = unlimited")
        is_visible = frame.winfo_manager() == "pack"
        if should_show and not is_visible:
            limit_var.set(str(default_limit))
            frame.pack(side="right")
        elif not should_show and is_visible:
            limit_var.set("1")
            frame.pack_forget()

    def _format_end_after_interval(self, seconds):
        seconds = int(seconds)
        hours, remainder = divmod(seconds, 3600)
        minutes, remaining_seconds = divmod(remainder, 60)
        parts = []
        if hours:
            parts.append(f"{hours} h")
        if minutes:
            parts.append(f"{minutes} min")
        if remaining_seconds:
            parts.append(f"{remaining_seconds} sec")
        return " ".join(parts) if parts else "0 sec"

    def _preview_timer_fields(
            self, running, duration, clock, status, bar, bar_fill,
            empty_status):
        if running:
            return
        if duration > 0:
            clock.config(text=fmt(duration))
            status.config(text="Ready — remaining time set")
            fraction = 1
        else:
            clock.config(text="--:--:--")
            status.config(text=empty_status)
            fraction = 0
        self.set_bar(bar, bar_fill, fraction, hp_color(fraction))

    def _restart_timer_cycle(
            self, timer, duration, hours, minutes, seconds, clock, status,
            bar, bar_fill, tick_callback):
        setattr(self, f"{timer}_end_time", time.monotonic() + duration)
        setattr(self, f"{timer}_total_s", duration)
        set_duration_fields(duration, hours, minutes, seconds)
        clock.config(text=fmt(duration))
        status.config(text=f"{timer.capitalize()} timer running")
        self.set_bar(bar, bar_fill, 1, hp_color(1))
        self._reset_voice_warning_state(timer, duration)
        self.root.after(200, tick_callback)

    def _build_sound_row(self, card, sound_var, timer):
        sound_row = tk.Frame(card, bg=PANEL)
        sound_row.pack(fill="x", pady=(5, 0))
        tk.Label(sound_row, text="Sound", bg=PANEL, fg=TEXT,
                 font=(FONT, 9)).pack(side="left")
        controls = tk.Frame(sound_row, bg=PANEL)
        controls.pack(side="right")
        sound_options = tuple(SOUND_PRESETS)
        option = tk.OptionMenu(controls, sound_var, *sound_options)
        option.config(
            bg=BTN, fg=TEXT, activebackground=BTN_HOVER,
            activeforeground=YELLOW, relief="raised", bd=2,
            highlightthickness=0, font=(FONT, 9, "bold"),
            width=max(map(len, [CHOOSE_SOUND] + list(sound_options))),
            anchor="w", cursor="hand2")
        option["menu"].config(
            bg=PANEL, fg=TEXT, activebackground=BTN,
            activeforeground=YELLOW, font=(FONT, 9), bd=1)
        option.pack(side="left")
        BevelButton(
            controls, "Test sound", lambda: self.test_sound(sound_var, timer)
        ).pack(side="left", padx=(5, 0))

    # ------------------------------------------------------- potions ------
    def on_potion(self, name):
        """Picking a potion sets the signal interval to its duration."""
        minutes = POTIONS.get(name)
        if minutes is None:
            if not self.potion_custom_edited:
                self.reset_potion_timer()
                return
            self.potion_custom_edited = True
            if not self.running:
                self._show_potion_ready(
                    "Choose a potion or enter a custom interval")
            return
        self.potion_custom_edited = False
        self._setting = True
        try:
            set_duration_fields(
                round(minutes * 60), self.interval_hours_var,
                self.interval_var, self.interval_seconds_var)
        finally:
            self._setting = False
        self._update_end_after_visibility(
            self.potion_end_after_frame,
            self.signal_limit_var,
            round(minutes * 60),
            hide_at_max=True)
        if not self.running:
            self._show_potion_ready(
                "Ready — edit the interval or start the preset")

    def reset_potion_timer(self):
        self.running = False
        self.start_time = 0.0
        self.interval_s = 0
        self.fired = 0
        self.signal_limit = 1
        self.signal_limit_var.set("1")
        self.start_btn.restyle("Start potion timer", GREEN_TXT)
        self.potion_custom_edited = False
        self._setting = True
        try:
            set_duration_fields(
                0, self.interval_hours_var,
                self.interval_var, self.interval_seconds_var)
        finally:
            self._setting = False
        self._update_end_after_visibility(
            self.potion_end_after_frame, self.signal_limit_var, 0,
            hide_at_max=True)
        self.reset_display()

    def load_potion_icons(self):
        """Icons from the icon folder if found, else generic flasks."""
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        files = find_icon_files(base)
        icons = {CUSTOM: tk.PhotoImage(width=ICON_SIZE, height=ICON_SIZE)}  # blank
        missing = []
        for label, name in LABEL_TO_NAME.items():
            img = None
            path = match_icon(name, files)
            if path:
                try:
                    img = tk.PhotoImage(file=path)
                    factor = -(-max(img.width(), img.height()) // ICON_SIZE)
                    if factor > 1:
                        img = img.subsample(factor, factor)
                except Exception:
                    img = None
            if img is None:
                missing.append(name)
                img = make_flask(*flask_colors(name)).zoom(2)
            icons[label] = img
        if missing:
            try:  # visible only when started from a terminal
                print("No icon file found for:", ", ".join(missing))
            except Exception:
                pass
        return icons

    def load_amulet_icons(self):
        """Loads amulet images from images/amulets, matching names to files."""
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        files = find_icon_files(base, (os.path.join("images", "amulets"),))
        icons = {CHOOSE_AMULET: tk.PhotoImage(width=ICON_SIZE, height=ICON_SIZE)}
        for label, (name, _minutes) in AMULETS.items():
            path = match_icon(name, files)
            if path:
                try:
                    image = tk.PhotoImage(file=path)
                    factor = -(-max(image.width(), image.height()) // ICON_SIZE)
                    if factor > 1:
                        image = image.subsample(factor, factor)
                    icons[label] = image
                    continue
                except tk.TclError as exc:
                    print(f"Could not load amulet icon {path}: {exc}")
            icons[label] = tk.PhotoImage(width=ICON_SIZE, height=ICON_SIZE)
        return icons

    def load_ring_icons(self):
        """Loads ring images from images/rings, matching names to files."""
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        files = find_icon_files(base, (os.path.join("images", "rings"),))
        icons = {CHOOSE_RING: tk.PhotoImage(width=ICON_SIZE, height=ICON_SIZE)}
        for label, (name, _minutes) in RINGS.items():
            path = match_icon(name, files)
            if path:
                try:
                    image = tk.PhotoImage(file=path)
                    factor = -(-max(image.width(), image.height()) // ICON_SIZE)
                    if factor > 1:
                        image = image.subsample(factor, factor)
                    icons[label] = image
                    continue
                except tk.TclError as exc:
                    print(f"Could not load ring icon {path}: {exc}")
            icons[label] = tk.PhotoImage(width=ICON_SIZE, height=ICON_SIZE)
        return icons

    def load_imbuing_icons(self):
        """Loads imbuement images from images/imbuing."""
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        files = find_icon_files(base, (os.path.join("images", "imbuing"),))
        icons = {
            CHOOSE_IMBUEMENT: tk.PhotoImage(width=ICON_SIZE, height=ICON_SIZE)
        }
        for label, (name, _hours) in IMBUEMENTS.items():
            path = match_icon(name, files)
            if path:
                try:
                    image = tk.PhotoImage(file=path)
                    factor = -(-max(image.width(), image.height()) // ICON_SIZE)
                    if factor > 1:
                        image = image.subsample(factor, factor)
                    icons[label] = image
                    continue
                except tk.TclError as exc:
                    print(f"Could not load imbuement icon {path}: {exc}")
            icons[label] = tk.PhotoImage(width=ICON_SIZE, height=ICON_SIZE)
        return icons

    def _build_amulet_timer(self, parent):
        card = inset(parent, padx=8, pady=6)
        self.amulet_card = card
        card.pack(fill="x", pady=(8, 0))
        section_header(card, "Amulet Timer")

        selection = tk.Frame(card, bg=PANEL)
        selection.pack(fill="x")
        tk.Label(selection, text="Amulet", bg=PANEL, fg=TEXT,
                 font=(FONT, 9)).pack(side="left")
        self.amulet_icon_lbl = tk.Label(
            selection, bg=PANEL, image=self.amulet_icons[self.amulet_var.get()])
        self.amulet_icon_lbl.pack(side="left", padx=(8, 5))
        option = tk.OptionMenu(
            selection, self.amulet_var, CHOOSE_AMULET, *AMULETS,
            command=self.on_amulet_selected)
        option.config(bg=BTN, fg=TEXT, activebackground=BTN_HOVER,
                      activeforeground=YELLOW, relief="raised", bd=2,
                      highlightthickness=0, font=(FONT, 8, "bold"),
                      width=max(map(len, [CHOOSE_AMULET] + list(AMULETS))),
                      anchor="w", cursor="hand2")
        option["menu"].config(bg=PANEL, fg=TEXT, activebackground=BTN,
                              activeforeground=YELLOW, font=(FONT, 8), bd=1)
        for index, label in enumerate([CHOOSE_AMULET] + list(AMULETS)):
            option["menu"].entryconfigure(
                index, image=self.amulet_icons[label], compound="left")
        option.pack(side="left", padx=(5, 0))
        self.amulet_var.trace_add("write", self.update_amulet_icon)

        self._build_time_fields(
            card, "Time remaining", self.amulet_hours_var,
            self.amulet_remaining_var, self.amulet_seconds_var)
        for variable in (
                self.amulet_hours_var,
                self.amulet_remaining_var,
                self.amulet_seconds_var):
            variable.trace_add("write", self.update_amulet_end_after_visibility)
        initial_amulet = AMULETS.get(self.amulet_var.get())
        initial_time = fmt(initial_amulet[1] * 60) if initial_amulet else "--:--:--"
        self.amulet_clock = tk.Label(
            card, text=initial_time,
            bg=PANEL, fg=YELLOW, font=(FONT, 18, "bold"))
        self.amulet_clock.pack(pady=(5, 0))
        self.amulet_status = tk.Label(
            card, text="Choose an amulet or enter a custom time",
            bg=PANEL, fg=MUTED, font=(FONT, 8), wraplength=320,
            justify="center")
        self.amulet_status.pack(pady=(2, 0))
        self.amulet_bar, self.amulet_bar_fill = self._make_bar(card)

        buttons = tk.Frame(card, bg=PANEL)
        buttons.pack(side="bottom", fill="x", pady=(5, 0))
        self.amulet_start_btn = BevelButton(
            buttons, "Start amulet timer", self.toggle_amulet_timer,
            fg=GREEN_TXT)
        self.amulet_start_btn.pack(fill="x")

    def on_amulet_selected(self, label):
        """Load the selected amulet's wiki duration into the remaining-time fields."""
        if label == CHOOSE_AMULET:
            self.reset_amulet_timer()
            return
        name, minutes = AMULETS[label]
        remaining = minutes * 60
        self.amulet_preset_s = remaining
        set_duration_fields(
            remaining, self.amulet_hours_var,
            self.amulet_remaining_var, self.amulet_seconds_var)
        if self.amulet_running:
            self.apply_amulet_remaining()
        else:
            self.amulet_total_s = remaining
            self.amulet_clock.config(text=fmt(remaining))
            self.amulet_status.config(
                text=f"{name} - edit the remaining time of your amulet")
            self.set_bar(self.amulet_bar, self.amulet_bar_fill, 1, hp_color(1))

    def update_amulet_end_after_visibility(self, *_):
        try:
            remaining = self._read_amulet_remaining()
        except ValueError:
            return
        if self.amulet_running:
            self.apply_amulet_remaining()
            return
        self._preview_timer_fields(
            self.amulet_running, remaining, self.amulet_clock,
            self.amulet_status, self.amulet_bar, self.amulet_bar_fill,
            "Choose an amulet or enter a custom time")

    def reset_amulet_timer(self):
        self.amulet_running = False
        self.amulet_end_time = 0.0
        self.amulet_total_s = 0
        self.amulet_preset_s = 0
        self.amulet_fired = 0
        self.amulet_signal_limit = 1
        self.amulet_start_btn.restyle("Start amulet timer", GREEN_TXT)
        set_duration_fields(
            0, self.amulet_hours_var,
            self.amulet_remaining_var, self.amulet_seconds_var)
        self.amulet_clock.config(text="--:--:--")
        self.amulet_status.config(text="Choose an amulet or enter a custom time")
        self.set_bar(self.amulet_bar, self.amulet_bar_fill, 0, "#00bc00")

    def update_amulet_icon(self, *_):
        image = self.amulet_icons.get(self.amulet_var.get())
        if image is not None:
            self.amulet_icon_lbl.configure(image=image)

    def toggle_amulet_timer(self):
        if self.amulet_running:
            self.stop_amulet_timer()
        else:
            self.start_amulet_timer()

    def _read_amulet_remaining(self):
        return read_duration_fields(
            self.amulet_hours_var, self.amulet_remaining_var,
            self.amulet_seconds_var)

    def start_amulet_timer(self):
        try:
            remaining = self._read_amulet_remaining()
        except ValueError:
            messagebox.showerror(
                "Error", "Enter valid hours, minutes, and seconds.")
            return
        if remaining <= 0:
            messagebox.showerror("Error", "The remaining time must be greater than zero.")
            return
        self.amulet_signal_limit = 1
        self.amulet_fired = 0
        self.amulet_running = True
        self.amulet_total_s = remaining
        self.amulet_end_time = time.monotonic() + remaining
        self._reset_voice_warning_state("amulet", remaining)
        self.amulet_start_btn.restyle("Stop amulet timer", RED_TXT)
        self.amulet_status.config(text="Amulet timer running")
        self.tick_amulet_timer()

    def stop_amulet_timer(self):
        remaining = max(0, math.ceil(self.amulet_end_time - time.monotonic()))
        self.amulet_running = False
        self.amulet_start_btn.restyle("Start amulet timer", GREEN_TXT)
        set_duration_fields(
            remaining, self.amulet_hours_var,
            self.amulet_remaining_var, self.amulet_seconds_var)
        self.amulet_clock.config(text=fmt(remaining))
        self.amulet_status.config(text="Amulet timer stopped")
        fraction = remaining / self.amulet_total_s if self.amulet_total_s else 0
        self.set_bar(self.amulet_bar, self.amulet_bar_fill, fraction,
                     hp_color(fraction))

    def apply_amulet_remaining(self):
        try:
            remaining = self._read_amulet_remaining()
        except ValueError:
            messagebox.showerror(
                "Error", "Enter valid hours, minutes, and seconds.")
            return
        self.amulet_signal_limit = 1
        self.amulet_clock.config(text=fmt(remaining))
        if remaining == 0:
            if self.amulet_running:
                self.finish_amulet_timer()
            else:
                self.amulet_status.config(text="Ready")
                self.set_bar(self.amulet_bar, self.amulet_bar_fill, 0,
                             "#00bc00")
            return
        self.amulet_total_s = remaining
        if self.amulet_running:
            self.amulet_end_time = time.monotonic() + remaining
            self._reset_voice_warning_state("amulet", remaining)
            self.amulet_status.config(text="Amulet timer adjusted")
        else:
            self.amulet_status.config(text="Ready — remaining time set")
        self.set_bar(self.amulet_bar, self.amulet_bar_fill, 1, hp_color(1))

    def finish_amulet_timer(self):
        self.amulet_running = False
        self.amulet_start_btn.restyle("Start amulet timer", GREEN_TXT)
        self.amulet_clock.config(text="00:00:00")
        set_duration_fields(
            0, self.amulet_hours_var,
            self.amulet_remaining_var, self.amulet_seconds_var)
        self.amulet_status.config(text="Amulet time expired")
        self.set_bar(self.amulet_bar, self.amulet_bar_fill, 0, "#00bc00")
        self._play_timer_finish_sound("amulet")

    def tick_amulet_timer(self):
        if not self.amulet_running:
            return
        remaining = self.amulet_end_time - time.monotonic()
        if remaining <= 0:
            self.amulet_fired += 1
            if (self.amulet_signal_limit == 0
                    or self.amulet_fired < self.amulet_signal_limit):
                self.play_selected_sound(
                    self.amulet_sound_var, voice_event="amulet")
                self._restart_timer_cycle(
                    "amulet", self.amulet_preset_s or self.amulet_total_s,
                    self.amulet_hours_var, self.amulet_remaining_var,
                    self.amulet_seconds_var, self.amulet_clock,
                    self.amulet_status, self.amulet_bar,
                    self.amulet_bar_fill, self.tick_amulet_timer)
            else:
                self.finish_amulet_timer()
            return
        self._check_final_cycle_voice_warnings("amulet", remaining)
        seconds_left = math.ceil(remaining)
        self.amulet_clock.config(text=fmt(seconds_left))
        fraction = remaining / self.amulet_total_s
        self.set_bar(self.amulet_bar, self.amulet_bar_fill, fraction,
                     hp_color(fraction))
        self.root.after(200, self.tick_amulet_timer)

    def _build_ring_timer(self, parent):
        card = inset(parent, padx=8, pady=6)
        self.ring_card = card
        card.pack(fill="x")
        section_header(card, "Ring Timer")

        selection = tk.Frame(card, bg=PANEL)
        selection.pack(fill="x")
        tk.Label(selection, text="Ring", bg=PANEL, fg=TEXT,
                 font=(FONT, 9)).pack(side="left")
        self.ring_icon_lbl = tk.Label(
            selection, bg=PANEL, image=self.ring_icons[self.ring_var.get()])
        self.ring_icon_lbl.pack(side="left", padx=(8, 5))
        option = tk.OptionMenu(
            selection, self.ring_var, CHOOSE_RING, *RINGS,
            command=self.on_ring_selected)
        option.config(bg=BTN, fg=TEXT, activebackground=BTN_HOVER,
                      activeforeground=YELLOW, relief="raised", bd=2,
                      highlightthickness=0, font=(FONT, 8, "bold"),
                      width=max(map(len, [CHOOSE_RING] + list(RINGS))),
                      anchor="w", cursor="hand2")
        option["menu"].config(bg=PANEL, fg=TEXT, activebackground=BTN,
                              activeforeground=YELLOW, font=(FONT, 8), bd=1)
        for index, label in enumerate([CHOOSE_RING] + list(RINGS)):
            option["menu"].entryconfigure(
                index, image=self.ring_icons[label], compound="left")
        option.pack(side="left", padx=(5, 0))
        self.ring_var.trace_add("write", self.update_ring_icon)

        self._build_time_fields(
            card, "Time remaining", self.ring_hours_var,
            self.ring_remaining_var, self.ring_seconds_var)
        for variable in (
                self.ring_hours_var,
                self.ring_remaining_var,
                self.ring_seconds_var):
            variable.trace_add("write", self.update_ring_end_after_visibility)
        self.ring_clock = tk.Label(
            card, text="--:--:--", bg=PANEL, fg=YELLOW,
            font=(FONT, 18, "bold"))
        self.ring_clock.pack(pady=(5, 0))
        self.ring_status = tk.Label(
            card, text="Choose a ring or enter a custom time",
            bg=PANEL, fg=MUTED, font=(FONT, 8), wraplength=320,
            justify="center")
        self.ring_status.pack(pady=(2, 0))
        self.ring_bar, self.ring_bar_fill = self._make_bar(card)

        buttons = tk.Frame(card, bg=PANEL)
        buttons.pack(side="bottom", fill="x", pady=(5, 0))
        self.ring_start_btn = BevelButton(
            buttons, "Start ring timer", self.toggle_ring_timer, fg=GREEN_TXT)
        self.ring_start_btn.pack(fill="x")

    def _build_imbuing_timer(self, parent):
        card = inset(parent, padx=8, pady=6)
        self.imbuing_card = card
        card.pack(fill="x", pady=(8, 0))
        section_header(card, "Imbuing Timer")

        list_container = tk.Frame(card, bg=PANEL)
        list_container.pack(fill="both", expand=True, pady=(5, 0))
        self.imbuing_canvas = tk.Canvas(
            list_container, height=self.imbuing_view_height,
            bg=PANEL, highlightthickness=0,
            bd=0)
        scrollbar = PixelScrollbar(
            list_container, command=self.imbuing_canvas.yview,
            width=self.scrollbar_width)
        self.imbuing_canvas.configure(yscrollcommand=scrollbar.set)
        self.imbuing_canvas.pack(side="left", fill="both", expand=True)
        self.imbuing_scrollbar = scrollbar
        self.imbuing_rows_frame = tk.Frame(self.imbuing_canvas, bg=PANEL)
        self.imbuing_rows_window = self.imbuing_canvas.create_window(
            (0, 0), window=self.imbuing_rows_frame, anchor="nw")
        self.imbuing_rows_frame.bind(
            "<Configure>",
            lambda _event: self.imbuing_canvas.configure(
                scrollregion=self.imbuing_canvas.bbox("all")))
        self.imbuing_canvas.bind(
            "<Configure>",
            lambda event: self.imbuing_canvas.itemconfigure(
                self.imbuing_rows_window, width=event.width))

        self.imbuing_empty_button = BevelButton(
            self.imbuing_canvas, "Add imbuement",
            self.add_imbuing_timer, fg=YELLOW)
        self.imbuing_empty_button.place(
            relx=0.5, rely=0.5, anchor="center")

        self.imbuing_actions = tk.Frame(card, bg=PANEL, height=34)
        self.imbuing_actions.pack(fill="x", pady=(5, 0))
        self.imbuing_actions.pack_propagate(False)
        self.imbuing_add_button = BevelButton(
            self.imbuing_actions, "Add imbuement",
            self.add_imbuing_timer, fg=YELLOW)
        self.imbuing_start_all_button = BevelButton(
            self.imbuing_actions, "Start all imbuement timers",
            self.start_all_imbuing_timers, fg=GREEN_TXT)
        self.imbuing_add_button.pack(
            side="left", fill="x", expand=True, padx=(0, 3))
        self.imbuing_start_all_button.pack(
            side="left", fill="x", expand=True, padx=(3, 0))
        self.imbuing_add_button.pack_forget()
        self.imbuing_start_all_button.pack_forget()

    def _build_volume_section(self, parent):
        card = inset(parent, padx=8, pady=6)
        card.pack(fill="x", pady=(4, 0))
        BevelButton(
            card, "Start all timers",
            self.start_all_timers, fg=GREEN_TXT
        ).pack(fill="x", pady=(0, 5))
        row = tk.Frame(card, bg=PANEL)
        row.pack(fill="x")
        tk.Label(row, text="Alert volume (all timers)", bg=PANEL, fg=TEXT,
                 font=(FONT, 9)).pack(side="left")
        self.volume_slider = VolumeSlider(
            row, self.volume_var, width=110,
            command=lambda value: self.vol_lbl.config(text=f"{value}%")
        )
        self.volume_slider.pack(side="left", padx=(10, 0))
        self.volume_slider.set_scale(self.ui_scale)
        self.vol_lbl = tk.Label(row, text="70%", width=5, bg=PANEL, fg=YELLOW,
                                font=(FONT, 9, "bold"))
        self.vol_lbl.pack(side="left")
        BevelButton(
            card, "Reset all presets", self.reset_all_presets, fg=RED_TXT
        ).pack(fill="x", pady=(5, 0))

    def on_ring_selected(self, label):
        """Load the selected ring's wiki duration into the time fields."""
        if label == CHOOSE_RING:
            self.reset_ring_timer()
            return
        name, minutes = RINGS[label]
        total_seconds = round(minutes * 60)
        self.ring_preset_s = total_seconds
        set_duration_fields(
            total_seconds, self.ring_hours_var,
            self.ring_remaining_var, self.ring_seconds_var)
        if self.ring_running:
            self.apply_ring_remaining()
        else:
            self.ring_total_s = total_seconds
            self.ring_clock.config(text=fmt(total_seconds))
            self.ring_status.config(
                text=f"{name} - edit the remaining time of your ring")
            self.set_bar(self.ring_bar, self.ring_bar_fill, 1, hp_color(1))

    def update_ring_end_after_visibility(self, *_):
        try:
            remaining = self._read_ring_remaining()
        except ValueError:
            return
        if self.ring_running:
            self.apply_ring_remaining()
            return
        self._preview_timer_fields(
            self.ring_running, remaining, self.ring_clock,
            self.ring_status, self.ring_bar, self.ring_bar_fill,
            "Choose a ring or enter a custom time")

    def reset_ring_timer(self):
        self.ring_running = False
        self.ring_end_time = 0.0
        self.ring_total_s = 0
        self.ring_preset_s = 0
        self.ring_fired = 0
        self.ring_signal_limit = 1
        self.ring_start_btn.restyle("Start ring timer", GREEN_TXT)
        set_duration_fields(
            0, self.ring_hours_var,
            self.ring_remaining_var, self.ring_seconds_var)
        self.ring_clock.config(text="--:--:--")
        self.ring_status.config(text="Choose a ring or enter a custom time")
        self.set_bar(self.ring_bar, self.ring_bar_fill, 0, "#00bc00")

    def update_ring_icon(self, *_):
        image = self.ring_icons.get(self.ring_var.get())
        if image is not None:
            self.ring_icon_lbl.configure(image=image)

    def toggle_ring_timer(self):
        if self.ring_running:
            self.stop_ring_timer()
        else:
            self.start_ring_timer()

    def _read_ring_remaining(self):
        return read_duration_fields(
            self.ring_hours_var, self.ring_remaining_var,
            self.ring_seconds_var)

    def start_ring_timer(self):
        try:
            remaining = self._read_ring_remaining()
        except ValueError:
            messagebox.showerror(
                "Error", "Enter valid hours, minutes, and seconds.")
            return
        if remaining <= 0:
            messagebox.showerror("Error", "The remaining time must be greater than zero.")
            return
        self.ring_signal_limit = 1
        self.ring_fired = 0
        self.ring_running = True
        self.ring_total_s = remaining
        self.ring_end_time = time.monotonic() + remaining
        self._reset_voice_warning_state("ring", remaining)
        self.ring_start_btn.restyle("Stop ring timer", RED_TXT)
        self.ring_status.config(text="Ring timer running")
        self.tick_ring_timer()

    def stop_ring_timer(self):
        remaining = max(0, math.ceil(self.ring_end_time - time.monotonic()))
        self.ring_running = False
        self.ring_start_btn.restyle("Start ring timer", GREEN_TXT)
        set_duration_fields(
            remaining, self.ring_hours_var,
            self.ring_remaining_var, self.ring_seconds_var)
        self.ring_clock.config(text=fmt(remaining))
        self.ring_status.config(text="Ring timer stopped")
        fraction = remaining / self.ring_total_s if self.ring_total_s else 0
        self.set_bar(self.ring_bar, self.ring_bar_fill, fraction,
                     hp_color(fraction))

    def apply_ring_remaining(self):
        try:
            remaining = self._read_ring_remaining()
        except ValueError:
            messagebox.showerror(
                "Error", "Enter valid hours, minutes, and seconds.")
            return
        self.ring_signal_limit = 1
        self.ring_clock.config(text=fmt(remaining))
        if remaining == 0:
            if self.ring_running:
                self.finish_ring_timer()
            else:
                self.ring_status.config(text="Ready")
                self.set_bar(self.ring_bar, self.ring_bar_fill, 0, "#00bc00")
            return
        self.ring_total_s = remaining
        if self.ring_running:
            self.ring_end_time = time.monotonic() + remaining
            self._reset_voice_warning_state("ring", remaining)
            self.ring_status.config(text="Ring timer adjusted")
        else:
            self.ring_status.config(text="Ready — remaining time set")
        self.set_bar(self.ring_bar, self.ring_bar_fill, 1, hp_color(1))

    def finish_ring_timer(self):
        self.ring_running = False
        self.ring_start_btn.restyle("Start ring timer", GREEN_TXT)
        self.ring_clock.config(text="00:00:00")
        set_duration_fields(
            0, self.ring_hours_var,
            self.ring_remaining_var, self.ring_seconds_var)
        self.ring_status.config(text="Ring time expired")
        self.set_bar(self.ring_bar, self.ring_bar_fill, 0, "#00bc00")
        self._play_timer_finish_sound("ring")

    def tick_ring_timer(self):
        if not self.ring_running:
            return
        remaining = self.ring_end_time - time.monotonic()
        if remaining <= 0:
            self.ring_fired += 1
            if (self.ring_signal_limit == 0
                    or self.ring_fired < self.ring_signal_limit):
                self.play_selected_sound(
                    self.ring_sound_var, voice_event="ring")
                self._restart_timer_cycle(
                    "ring", self.ring_preset_s or self.ring_total_s,
                    self.ring_hours_var, self.ring_remaining_var,
                    self.ring_seconds_var, self.ring_clock,
                    self.ring_status, self.ring_bar,
                    self.ring_bar_fill, self.tick_ring_timer)
            else:
                self.finish_ring_timer()
            return
        self._check_final_cycle_voice_warnings("ring", remaining)
        seconds_left = math.ceil(remaining)
        self.ring_clock.config(text=fmt(seconds_left))
        fraction = remaining / self.ring_total_s
        self.set_bar(self.ring_bar, self.ring_bar_fill, fraction,
                     hp_color(fraction))
        self.root.after(200, self.tick_ring_timer)

    def add_imbuing_timer(self):
        timer = {
            "running": False,
            "end_time": 0.0,
            "total_s": 0,
            "hours_var": tk.StringVar(value="0"),
            "remaining_var": tk.StringVar(value="0"),
            "seconds_var": tk.StringVar(value="0"),
            "var": tk.StringVar(value=CHOOSE_IMBUEMENT),
            "multiple": False,
            "warning_fired": {
                threshold: True
                for threshold in VOICE_WARNING_FILES["imbuing"]
            },
        }
        self.imbuing_timers.append(timer)
        if len(self.imbuing_timers) == 1:
            self.imbuing_empty_button.place_forget()
            self.imbuing_scrollbar.pack(side="right", fill="y")
            self.imbuing_add_button.pack(
                side="left", fill="x", expand=True, padx=(0, 3))
            self.imbuing_start_all_button.pack(
                side="left", fill="x", expand=True, padx=(3, 0))

        row = tk.Frame(
            self.imbuing_rows_frame, bg=PANEL, bd=2, relief="ridge",
            padx=6, pady=4)
        row.pack(fill="x", pady=(0, 5))
        timer["row"] = row

        selection = tk.Frame(row, bg=PANEL)
        selection.pack(fill="x")
        tk.Label(selection, text="Imbuement", bg=PANEL, fg=TEXT,
                 font=(FONT, 9)).pack(side="left")
        timer["icon_lbl"] = tk.Label(
            selection, bg=PANEL,
            image=self.imbuing_icons[CHOOSE_IMBUEMENT])
        timer["icon_lbl"].pack(side="left", padx=(8, 5))
        option = tk.OptionMenu(
            selection, timer["var"], CHOOSE_IMBUEMENT,
            MULTIPLE_IMBUEMENT, *IMBUEMENTS,
            command=lambda label, item=timer:
                self.on_imbuement_selected(label, item))
        option.config(
            bg=BTN, fg=TEXT, activebackground=BTN_HOVER,
            activeforeground=YELLOW, relief="raised", bd=2,
            highlightthickness=0, font=(FONT, 8, "bold"),
            width=max(map(len, [
                CHOOSE_IMBUEMENT, MULTIPLE_IMBUEMENT] + list(IMBUEMENTS))),
            anchor="w", cursor="hand2")
        option["menu"].config(
            bg=PANEL, fg=TEXT, activebackground=BTN,
            activeforeground=YELLOW, font=(FONT, 8), bd=1)
        for index, label in enumerate([
                CHOOSE_IMBUEMENT, MULTIPLE_IMBUEMENT] + list(IMBUEMENTS)):
            if label in self.imbuing_icons:
                option["menu"].entryconfigure(
                    index, image=self.imbuing_icons[label], compound="left")
        option.pack(side="left", padx=(5, 0))
        timer["remove_btn"] = BevelButton(
            selection, "Remove",
            lambda item=timer: self.remove_imbuing_timer(item),
            fg=RED_TXT)
        timer["remove_btn"].pack(side="right", padx=(4, 0))

        timer["var"].trace_add(
            "write",
            lambda *_args, item=timer: self.update_imbuing_icon(item))
        self._build_time_fields(
            row, "Time remaining", timer["hours_var"],
            timer["remaining_var"], timer["seconds_var"])

        info = tk.Frame(row, bg=PANEL)
        info.pack(fill="x", pady=(3, 0))
        timer["clock"] = tk.Label(
            info, text="--:--:--", bg=PANEL, fg=YELLOW,
            font=(FONT, 15, "bold"))
        timer["clock"].pack(side="left")
        timer["status"] = tk.Label(
            info, text="Choose an imbuement or enter a custom time",
            bg=PANEL, fg=MUTED, font=(FONT, 8), wraplength=220,
            justify="left")
        timer["status"].pack(side="left", fill="x", expand=True, padx=(8, 4))
        timer["start_btn"] = BevelButton(
            info, "Start", lambda item=timer:
                self.toggle_imbuing_timer(item), fg=GREEN_TXT)
        timer["start_btn"].pack(side="right")
        timer["bar"], timer["bar_fill"] = self._make_bar(row)

        for variable in (
                timer["hours_var"], timer["remaining_var"],
                timer["seconds_var"]):
            variable.trace_add(
                "write",
                lambda *_args, item=timer:
                    self.update_imbuing_preview(item))
        self._update_imbuing_remove_buttons()
        self.root.after_idle(
            lambda: self.imbuing_canvas.yview_moveto(1.0))

    def start_all_imbuing_timers(self):
        timers_to_start = []
        for index, timer in enumerate(self.imbuing_timers, start=1):
            if timer["running"]:
                continue
            try:
                remaining = self._read_imbuing_remaining(timer)
            except ValueError:
                messagebox.showerror(
                    "Error",
                    f"Enter valid hours, minutes, and seconds in imbuing timer {index}.",
                    parent=self.root)
                return
            if remaining > 0:
                timers_to_start.append(timer)

        if not timers_to_start:
            messagebox.showinfo(
                "Imbuing timers",
                "There are no stopped imbuing timers with time set to start.",
                parent=self.root)
            return
        for timer in timers_to_start:
            self.start_imbuing_timer(timer)

    def start_all_timers(self):
        started = 0

        if not self.running:
            try:
                potion_interval = read_duration_fields(
                    self.interval_hours_var,
                    self.interval_var,
                    self.interval_seconds_var)
            except ValueError:
                potion_interval = 0
            if potion_interval > 0:
                self.start()
                started += 1

        if not self.amulet_running:
            try:
                amulet_remaining = self._read_amulet_remaining()
            except ValueError:
                amulet_remaining = 0
            if amulet_remaining > 0:
                self.start_amulet_timer()
                started += 1

        if not self.ring_running:
            try:
                ring_remaining = self._read_ring_remaining()
            except ValueError:
                ring_remaining = 0
            if ring_remaining > 0:
                self.start_ring_timer()
                started += 1

        for timer in self.imbuing_timers:
            if timer["running"]:
                continue
            try:
                remaining = self._read_imbuing_remaining(timer)
            except ValueError:
                continue
            if remaining > 0:
                self.start_imbuing_timer(timer)
                started += 1

        if started == 0:
            messagebox.showinfo(
                "Timers",
                "There are no stopped timers with time set to start.",
                parent=self.root)

    def _update_imbuing_remove_buttons(self):
        for timer in self.imbuing_timers:
            timer["remove_btn"].configure(text="Remove")

    def remove_imbuing_timer(self, timer):
        if timer not in self.imbuing_timers:
            return
        timer["running"] = False
        self.imbuing_timers.remove(timer)
        timer["row"].destroy()
        if not self.imbuing_timers:
            self.imbuing_add_button.pack_forget()
            self.imbuing_start_all_button.pack_forget()
            self.imbuing_scrollbar.pack_forget()
            self.imbuing_empty_button.place(
                relx=0.5, rely=0.5, anchor="center")
        self._update_imbuing_remove_buttons()

    def on_imbuement_selected(self, label, timer):
        """Load the selected imbuement duration into this timer's fields."""
        if label == CHOOSE_IMBUEMENT:
            self.reset_imbuing_timer(timer)
            return
        if label == MULTIPLE_IMBUEMENT:
            timer["multiple"] = True
            timer["running"] = False
            timer["end_time"] = 0.0
            timer["total_s"] = 0
            set_duration_fields(
                0, timer["hours_var"],
                timer["remaining_var"], timer["seconds_var"])
            timer["clock"].config(text="--:--:--")
            timer["status"].config(text="Multiple imbuement mode")
            timer["start_btn"].restyle("Start", GREEN_TXT)
            self.set_bar(timer["bar"], timer["bar_fill"], 0, "#00bc00")
            return
        timer["multiple"] = False
        name, hours = IMBUEMENTS[label]
        total_seconds = hours * 3600
        set_duration_fields(
            total_seconds, timer["hours_var"],
            timer["remaining_var"], timer["seconds_var"])
        if timer["running"]:
            self.apply_imbuing_remaining(timer)
        else:
            timer["total_s"] = total_seconds
            timer["clock"].config(text=fmt(total_seconds))
            timer["status"].config(
                text=f"{name} - edit the remaining time of your imbuing")
            self.set_bar(timer["bar"], timer["bar_fill"], 1, hp_color(1))

    def reset_imbuing_timer(self, timer):
        timer["running"] = False
        timer["multiple"] = False
        timer["end_time"] = 0.0
        timer["total_s"] = 0
        timer["start_btn"].restyle("Start", GREEN_TXT)
        set_duration_fields(
            0, timer["hours_var"], timer["remaining_var"],
            timer["seconds_var"])
        timer["clock"].config(text="--:--:--")
        timer["status"].config(
            text="Choose an imbuement or enter a custom time")
        self.set_bar(timer["bar"], timer["bar_fill"], 0, "#00bc00")

    def update_imbuing_icon(self, timer, *_):
        image = self.imbuing_icons.get(timer["var"].get())
        if image is not None:
            timer["icon_lbl"].configure(image=image)

    def update_imbuing_preview(self, timer, *_):
        try:
            remaining = self._read_imbuing_remaining(timer)
        except ValueError:
            return
        if timer["running"]:
            self.apply_imbuing_remaining(timer)
            return
        self._preview_timer_fields(
            timer["running"], remaining, timer["clock"],
            timer["status"], timer["bar"], timer["bar_fill"],
            "Choose an imbuement or enter a custom time")

    def toggle_imbuing_timer(self, timer):
        if timer["running"]:
            self.stop_imbuing_timer(timer)
        else:
            self.start_imbuing_timer(timer)

    def _read_imbuing_remaining(self, timer):
        return read_duration_fields(
            timer["hours_var"], timer["remaining_var"],
            timer["seconds_var"])

    def start_imbuing_timer(self, timer):
        try:
            remaining = self._read_imbuing_remaining(timer)
        except ValueError:
            messagebox.showerror("Error", "Enter valid hours, minutes, and seconds.")
            return
        if remaining <= 0:
            messagebox.showerror("Error", "The remaining time must be greater than zero.")
            return
        timer["running"] = True
        timer["total_s"] = remaining
        timer["end_time"] = time.monotonic() + remaining
        self._reset_voice_warning_state(
            "imbuing", remaining, timer["warning_fired"])
        timer["start_btn"].restyle("Stop", RED_TXT)
        timer["status"].config(text="Imbuing timer running")
        self.tick_imbuing_timer(timer)

    def stop_imbuing_timer(self, timer):
        remaining = max(0, math.ceil(timer["end_time"] - time.monotonic()))
        timer["running"] = False
        timer["start_btn"].restyle("Start", GREEN_TXT)
        set_duration_fields(
            remaining, timer["hours_var"], timer["remaining_var"],
            timer["seconds_var"])
        timer["clock"].config(text=fmt(remaining))
        timer["status"].config(text="Imbuing timer stopped")
        fraction = remaining / timer["total_s"] if timer["total_s"] else 0
        self.set_bar(timer["bar"], timer["bar_fill"], fraction,
                     hp_color(fraction))

    def apply_imbuing_remaining(self, timer):
        try:
            remaining = self._read_imbuing_remaining(timer)
        except ValueError:
            messagebox.showerror(
                "Error", "Enter valid hours, minutes, and seconds.")
            return
        timer["clock"].config(text=fmt(remaining))
        if remaining == 0:
            if timer["running"]:
                self.finish_imbuing_timer(timer)
            else:
                timer["status"].config(text="Ready")
                self.set_bar(timer["bar"], timer["bar_fill"], 0, "#00bc00")
            return
        timer["total_s"] = remaining
        if timer["running"]:
            timer["end_time"] = time.monotonic() + remaining
            self._reset_voice_warning_state(
                "imbuing", remaining, timer["warning_fired"])
            timer["status"].config(text="Imbuing timer adjusted")
        else:
            timer["status"].config(text="Ready — remaining time set")
        self.set_bar(timer["bar"], timer["bar_fill"], 1, hp_color(1))

    def _check_imbuing_voice_warnings(self, timer, remaining):
        for threshold in sorted(
                VOICE_WARNING_FILES["imbuing"], reverse=True):
            if (not timer["warning_fired"][threshold]
                    and remaining <= threshold):
                timer["warning_fired"][threshold] = True
                filename = VOICE_WARNING_FILES["imbuing"][threshold]
                base = getattr(
                    sys, "_MEIPASS",
                    os.path.dirname(os.path.abspath(__file__)))
                path = os.path.join(base, "sounds", "voice", filename)
                self._group_imbuing_alert(
                    timer, f"warning-{threshold}", path)

    def _group_imbuing_alert(self, timer, group, path):
        multiple_running = sum(
            1 for item in self.imbuing_timers
            if item.get("multiple") and (
                item is timer or item["running"]))
        if not timer["multiple"] or multiple_running < 2:
            play_voice_warning(
                self.root, path, self.volume_var.get())
            return

        pending = self.imbuing_group_alerts.get(group)
        if pending is not None:
            self.root.after_cancel(pending)
        self.imbuing_group_alerts[group] = self.root.after(
            5000,
            lambda key=group, alert_path=path:
                self._play_grouped_imbuing_alert(key, alert_path))

    def _play_grouped_imbuing_alert(self, group, path):
        self.imbuing_group_alerts.pop(group, None)
        play_voice_warning(
            self.root, path, self.volume_var.get())

    def finish_imbuing_timer(self, timer):
        timer["running"] = False
        timer["start_btn"].restyle("Start", GREEN_TXT)
        timer["clock"].config(text="00:00:00")
        set_duration_fields(
            0, timer["hours_var"], timer["remaining_var"],
            timer["seconds_var"])
        timer["status"].config(text="Imbuement time expired")
        self.set_bar(timer["bar"], timer["bar_fill"], 0, "#00bc00")
        base = getattr(
            sys, "_MEIPASS",
            os.path.dirname(os.path.abspath(__file__)))
        self._group_imbuing_alert(
            timer, "finish",
            os.path.join(
                base, "sounds", "voice",
                VOICE_SOUND_FILES["imbuing"]))

    def tick_imbuing_timer(self, timer):
        if not timer["running"]:
            return
        remaining = timer["end_time"] - time.monotonic()
        if remaining <= 0:
            self.finish_imbuing_timer(timer)
            return
        self._check_imbuing_voice_warnings(timer, remaining)
        seconds_left = math.ceil(remaining)
        timer["clock"].config(text=fmt(seconds_left))
        fraction = remaining / timer["total_s"]
        self.set_bar(timer["bar"], timer["bar_fill"], fraction,
                     hp_color(fraction))
        self.root.after(200, lambda item=timer: self.tick_imbuing_timer(item))

    def update_potion_icon(self, *_):
        img = self.potion_icons.get(self.potion_var.get())
        if img is not None:
            self.potion_icon_lbl.configure(image=img)

    def on_manual_edit(self, *_):
        """Typing your own interval switches the dropdown back to Custom."""
        if not self._setting:
            self.potion_custom_edited = True
        if not self._setting and self.potion_var.get() != CUSTOM:
            self.potion_var.set(CUSTOM)
        if not self._setting and self.running:
            self.apply_potion_interval()
            return
        if not self._setting and not self.running:
            self._show_potion_ready(
                "Ready — edit the interval or start the timer")

    def _show_potion_ready(self, status):
        try:
            interval = read_duration_fields(
                self.interval_hours_var, self.interval_var,
                self.interval_seconds_var)
        except ValueError:
            interval = 0
        self._update_end_after_visibility(
            self.potion_end_after_frame, self.signal_limit_var, interval,
            hide_at_max=True)
        if interval <= 0:
            self.set_time_text("--:--:--")
            self.potion_status.config(text=status)
            self.set_bar(self.hp, self.hp_fill, 0, "#00bc00")
            return
        self.set_time_text(fmt(interval))
        self.potion_status.config(text=status)
        self.set_bar(self.hp, self.hp_fill, 1, hp_color(1))

    def apply_potion_interval(self):
        try:
            interval = read_duration_fields(
                self.interval_hours_var, self.interval_var,
                self.interval_seconds_var)
        except ValueError:
            messagebox.showerror(
                "Error", "Enter valid hours, minutes, and seconds.")
            return
        self._update_end_after_visibility(
            self.potion_end_after_frame, self.signal_limit_var, interval,
            hide_at_max=True)
        if interval == 0:
            self.interval_s = 0
            self.fired = 0
            self.signal_limit = 1
            self.signal_limit_var.set("1")
            if self.running:
                self._play_voice_sound("potion", self.volume_var.get())
                self.finish()
            else:
                self.set_time_text("00:00:00")
                self.potion_status.config(text="Ready")
                self.set_bar(self.hp, self.hp_fill, 0, "#00bc00")
            return
        if self.running:
            self.interval_s = interval
            self.start_time = time.monotonic() - self.fired * interval
            self._reset_voice_warning_state("potion", interval)
            self.set_time_text(fmt(interval))
            self.set_bar(self.hp, self.hp_fill, 1, hp_color(1))
            self.potion_status.config(text="Interval updated")

    def _make_bar(self, parent):
        frame = tk.Frame(
            parent, bg=BAR_BG, bd=2, relief="sunken",
            highlightthickness=1, highlightbackground=EDGE)
        frame.pack(pady=(2, 0))
        canvas = tk.Canvas(
            frame, width=self.BAR_W, height=self.BAR_H, bg=BAR_BG,
            highlightthickness=0)
        canvas.pack()
        fill = canvas.create_rectangle(
            0, 0, 0, self.BAR_H, fill="#00bc00", outline="")
        return canvas, fill

    # ------------------------------------------------------------ icon -----
    def set_icon(self):
        """Sets the window icon from the PNG file next to the script."""
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(base, "images", "rest images", "Tibia icon.png")
        if not os.path.exists(path):
            found = glob.glob(os.path.join(base, "*[Tt]ibia*.png"))
            path = found[0] if found else None
        if not path:
            return
        try:
            self.icon_img = tk.PhotoImage(file=path)  # keep a reference
            self.root.iconphoto(True, self.icon_img)
            factor = max(1, self.icon_img.width() // 40)
            self.logo = self.icon_img.subsample(factor, factor)  # small version for the header
        except Exception:
            pass

    def set_taskbar_icon(self):
        """Uses the hourglass for the taskbar and keeps the man as the window icon."""
        if not sys.platform.startswith("win"):
            return
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(base, "images", "rest images", "Tibia Timer icon.ico")
        if not os.path.exists(path):
            return

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.LoadImageW.argtypes = [
            ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint,
            ctypes.c_int, ctypes.c_int, ctypes.c_uint,
        ]
        user32.LoadImageW.restype = ctypes.c_void_p
        icon = user32.LoadImageW(None, path, 1, 16, 16, 0x10)
        if not icon:
            raise ctypes.WinError(ctypes.get_last_error())
        large_icon = user32.LoadImageW(None, path, 1, 32, 32, 0x10)
        if not large_icon:
            user32.DestroyIcon.argtypes = [ctypes.c_void_p]
            user32.DestroyIcon(icon)
            raise ctypes.WinError(ctypes.get_last_error())

        user32.GetAncestor.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        user32.GetAncestor.restype = ctypes.c_void_p
        hwnd = user32.GetAncestor(self.root.winfo_id(), 2)
        if not hwnd:
            user32.DestroyIcon.argtypes = [ctypes.c_void_p]
            user32.DestroyIcon(icon)
            user32.DestroyIcon(large_icon)
            raise ctypes.WinError(ctypes.get_last_error())
        user32.SendMessageW.argtypes = [
            ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p,
        ]
        user32.SendMessageW.restype = ctypes.c_void_p
        user32.SendMessageW(hwnd, 0x0080, 0, large_icon)
        user32.SendMessageW(hwnd, 0x0080, 2, icon)
        self.taskbar_icon_handle = [icon, large_icon]
        self.user32 = user32

    def release_taskbar_icon(self, event):
        if event.widget is self.root and getattr(self, "taskbar_icon_handle", None):
            self.user32.DestroyIcon.argtypes = [ctypes.c_void_p]
            for icon in self.taskbar_icon_handle:
                self.user32.DestroyIcon(icon)
            self.taskbar_icon_handle = []

    # ------------------------------------------------------- drawing -------
    def set_time_text(self, text, color=YELLOW):
        self.clock.config(text=text, fg=color)

    def set_bar(self, canvas, item, fraction, color):
        w = self.BAR_W * max(0.0, min(1.0, fraction))
        canvas.coords(item, 0, 0, w, self.BAR_H)
        canvas.itemconfigure(item, fill=color)

    def reset_display(self):
        if self.potion_var.get() == CUSTOM and not self.potion_custom_edited:
            self.set_time_text("--:--:--")
            self.potion_status.config(
                text="Choose a potion or enter a custom interval")
            self.set_bar(self.hp, self.hp_fill, 0, "#00bc00")
            return
        status = ("Choose a potion or enter a custom interval"
                  if self.potion_var.get() == CUSTOM
                  else "Ready — edit the interval or start the preset")
        self._show_potion_ready(status)

    # ------------------------------------------------------- controls ------
    def test_sound(self, sound_var, timer):
        voice_event = timer if timer != "potion" else None
        self.play_selected_sound(
            sound_var, times=1, voice_event=voice_event)

    def play_selected_sound(self, sound_var, times=3, voice_event=None):
        sound = sound_var.get()
        volume = self.volume_var.get()
        if sound == VOICE_SOUND:
            if voice_event is not None:
                self._play_voice_sound(voice_event, volume)
        elif sound in SOUND_PRESETS:
            play_sound(times, volume, sound)

    def _play_voice_sound(self, event, volume):
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(
            base, "sounds", "voice", VOICE_SOUND_FILES[event])
        play_voice_warning(self.root, path, volume)

    def _play_timer_finish_sound(self, timer):
        self._play_voice_sound(timer, self.volume_var.get())

    def toggle(self):
        if self.running:
            self.stop()
        else:
            self.start()

    def start(self):
        try:
            interval_total = read_duration_fields(
                self.interval_hours_var, self.interval_var,
                self.interval_seconds_var)
            self._update_end_after_visibility(
                self.potion_end_after_frame,
                self.signal_limit_var,
                interval_total,
                hide_at_max=True)
            signal_limit = int(self.signal_limit_var.get())
        except ValueError:
            messagebox.showerror(
                "Error", "Please enter valid hours, minutes, seconds, and signal limit.")
            return
        if signal_limit < 0:
            messagebox.showerror(
                "Error", "The signal limit must be non-negative.")
            return
        if interval_total <= 0:
            messagebox.showerror("Error", "The interval must be greater than zero.")
            return

        self.interval_s = interval_total
        self.signal_limit = signal_limit
        self.fired = 0
        self.start_time = time.monotonic()
        self._reset_voice_warning_state("potion", interval_total)
        self.running = True
        self.start_btn.restyle("Stop potion timer", RED_TXT)
        self.set_time_text("--:--:--")
        self.potion_status.config(text="Potion timer running")
        self.tick()

    def stop(self):
        self.running = False
        self.start_btn.restyle("Start potion timer", GREEN_TXT)
        self.reset_display()

    def finish(self):
        self.running = False
        self.start_btn.restyle("Start potion timer", GREEN_TXT)
        self.set_time_text("00:00:00")
        self.potion_status.config(text="Timer complete")
        self.set_bar(self.hp, self.hp_fill, 0, "#00bc00")

    def tick(self):
        if not self.running:
            return
        elapsed = time.monotonic() - self.start_time

        # the signal is due; if the PC slept, skip the missed ones, play once
        if elapsed >= (self.fired + 1) * self.interval_s - 1e-6:
            self.fired = max(self.fired + 1,
                             int((elapsed + 1e-6) // self.interval_s))
            reached_limit = self.signal_limit > 0 and self.fired >= self.signal_limit
            if reached_limit:
                volume = self.volume_var.get()
                self._play_voice_sound("potion", volume)
            else:
                self.play_selected_sound(self.sound_var)
            if reached_limit:
                self.finish()
                return
            self._reset_voice_warning_state("potion", self.interval_s)

        left = (self.fired + 1) * self.interval_s - elapsed
        if (self.signal_limit > 0
                and self.fired + 1 >= self.signal_limit):
            self._check_voice_warnings("potion", left)
        frac = max(0.0, min(1.0, left / self.interval_s))
        self.set_time_text(fmt(left))
        self.set_bar(self.hp, self.hp_fill, frac, hp_color(frac))
        self.root.after(200, self.tick)


if __name__ == "__main__":
    if sys.platform.startswith("win"):
        shell32 = ctypes.WinDLL("shell32", use_last_error=True)
        set_app_id = shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = [ctypes.c_wchar_p]
        set_app_id.restype = ctypes.c_long
        result = set_app_id("TibiaTimer.Desktop.Application")
        if result != 0:
            raise OSError(f"Could not set Windows app ID (HRESULT {result:#x}).")
    root = tk.Tk()
    TimerApp(root)
    root.mainloop()