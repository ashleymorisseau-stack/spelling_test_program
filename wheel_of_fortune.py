#!/usr/bin/env python3
"""
NVDA-Friendly Audio Wheel of Fortune -- wxPython GUI version.

Run it with:
    python3 wheel_of_fortune.py
or, on Windows, double-click run_wheel.bat.

This is a full Wheel of Fortune game designed for audio and screen-reader
use. It follows the same NVDA-first design as spelling_test.py:

- Only native wx controls: radio box, buttons, text boxes, static text.
  No custom-drawn controls, no image-only buttons, no colour-only feedback.
- Every control has a visible label and an accessible name (SetName).
- Controls are created in logical tab order.
- All feedback is plain text in the feedback area. Sound effects are
  extra only; everything they say is also written as text.
- Focus moves only to the next sensible place (Spin, Pass Turn, New
  Game). Focus is never stolen while you are typing, and the program
  never auto-advances: after a Bankrupt, a Bankruptcy or a wrong
  solve you must press Give Up to pass the turn yourself.
- Sounds are generated programmatically (no audio files needed),
  except for one: the theme song. When the window opens, the
  30-second theme song in Sounds/Theme Song 30 Seconds.mp3 plays
  once (a trim taken from the start of Sounds/Theme Song.mp3,
  which is about 3 minutes 5 seconds and is kept untouched).
  It plays in the background and never blocks the window, never
  steals focus, and never auto-advances the game. If pygame or
  the file is missing, the game just starts silently.
  The game sounds are: tick-tick-tick while the wheel spins and slows, a cash jingle for a
  money amount, a sad slide for Bankrupt/Bankruptcy, a ding for a
  letter found, a low boop for a letter not found, and a fanfare for
  a win. If pygame is not installed, the program falls back to the
  system beep (the spin ticks stay silent).
  Intro order, when the window opens: the 30-second theme song
  starts, clapping plays with the theme and again when the theme
  finishes (about 30 seconds in), the announcer (Charlie Sheen
  voice) speaks over the theme, then the host Pat Sajak says
  welcome. The game does NOT auto-start after the intro; Ashley,
  the contestant, presses Start Game herself, and the 15-second
  next-scene groove plays when the game starts. Buying a vowel
  plays a soft bell, then a cash-register cha-ching. A vowel
  costs $100; a consonant costs $250.

How to play (classic rules, simplified for audio):
- 1 to 3 players. A category and a phrase are chosen at the start.
- On your turn you may: Spin the Wheel, Solve the Phrase, or
  Give Up (pass the turn).
- A money spin adds dollars to your bank. After a money spin you may
  also: Buy a Consonant ($250), Buy a Vowel ($100), spin again, solve
  or give up.
- Bankrupt or Bankruptcy wipes your bank, and you must pass the turn.
- A wrong guess at the phrase passes your turn; you keep your money.
- Solving the phrase correctly wins the game; you keep your bank.
- When every letter is revealed, you can only Solve or Give Up.
"""

import datetime
import io
import math
import os
import random
import re
import struct
import sys

try:
    import wx
except ImportError:
    print("Error: wxPython is not installed.", file=sys.stderr)
    print("Install it with: pip install wxPython", file=sys.stderr)
    print("Or run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

# Try to import pygame for sound, fallback to system beep if not available.
try:
    import pygame
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    SOUND_AVAILABLE = True
except Exception:
    SOUND_AVAILABLE = False


SAMPLE_RATE = 22050

# 24 spaces: 22 dollar amounts, one BANKRUPT and one BANKRUPTCY.
WHEEL_SPACES = [
    100, 300, 500, 250, 750, "BANKRUPT",
    400, 800, 200, 950, 600, "BANKRUPTCY",
    150, 450, 700, 350, 650, 100,
    850, 500, 300, 900, 250, 600,
]

VOWELS = set("AEIOU")

# 12 categories x 10 phrases = 120 phrases.
CATEGORY_PHRASES = {
    "Around the House": [
        "LIVING ROOM", "BEDROOM", "BATH TUB", "FRONT DOOR", "KITCHEN SINK",
        "WASHING MACHINE", "DUST BUNNY", "STAIRCASE", "GARDEN HOSE",
        "CURTAIN ROD",
    ],
    "In the Kitchen": [
        "WOODEN SPOON", "COFFEE MAKER", "SALT SHAKER", "RICE BOWL",
        "TOASTED BAGELS", "BUTTER KNIFE", "ONION SLICER", "PIE TIN",
        "KITCHEN TOWEL", "ELECTRIC KETTLE",
    ],
    "Things You Wear": [
        "SWIMMING CAP", "SUNGLASSES", "WOOLEN SCARF", "RAIN BOOTS", "HEADBAND",
        "BOW TIE", "ANKLE SOCKS", "SANDALS", "GLOVES", "BERET",
    ],
    "At the Beach": [
        "SAND CASTLE", "LIFEGUARD TOWER", "SURFBOARD", "SUNBURN", "TIDE POOL",
        "SHELL COLLECTION", "SUNSCREEN", "BEACH UMBRELLA", "SEASHELL",
        "BEACH TOWEL",
    ],
    "Sayings": [
        "BITE THE BULLET", "HIT THE ROAD", "OVER THE MOON", "BREAK THE ICE",
        "PIECE OF CAKE", "RAIN CHECK", "NICE AND EASY", "CROSS YOUR FINGERS",
        "TONGUE TIED", "EAR TO THE GROUND",
    ],
    "Occupations": [
        "CLOCK MAKER", "CARPENTER", "PHARMACIST", "LIFEGUARD", "LIBRARIAN",
        "FIRE FIGHTER", "BAKER", "DENTIST", "TRAFFIC COP", "YOGA TEACHER",
    ],
    "Animals": [
        "GOLDEN RETRIEVER", "PANDA BEAR", "OCTOPUS", "PENGUIN", "GIRAFFE",
        "ROOSTER", "DOVE", "BUTTERFLY", "MOOSE", "CHAMELEON",
    ],
    "Places You Visit": [
        "PUBLIC LIBRARY", "POST OFFICE", "AIRPORT", "PHARMACY", "ZOO",
        "CIRCUS", "STADIUM", "BAKERY", "MUSEUM", "FIRE STATION",
    ],
    "On the Farm": [
        "COW PEN", "GRAIN BARN", "RED ROOSTER", "HORSE SHOE", "SILO",
        "TRACTOR", "CHICKEN COOP", "FEED BAG", "HORSE STABLE", "MILK BUCKET",
    ],
    "In Space": [
        "SATELLITE", "LUNAR LANDER", "ASTEROID BELT", "ROCKET FUEL",
        "BLACK HOLE", "MOON BEAM", "TELESCOPE", "SHOOTING STAR", "COMET",
        "NEBULA",
    ],
    "Food and Drink": [
        "CHOCOLATE MILKSHAKE", "ORANGE JUICE", "PEPPERONI PIZZA", "GRAPEFRUIT",
        "STRAWBERRY SHORTCAKE", "CHICKEN NOODLE SOUP", "SOY SAUCE",
        "VANILLA ICE CREAM", "HOT DOG", "BURRITO",
    ],
    "Sports": [
        "BASEBALL GLOVE", "TENNIS RACKET", "CHEERLEADER", "GOLFER",
        "SWIMMING POOL", "HOCKEY STICK", "TRACK MEET", "WEIGHT LIFTER",
        "BOWLING ALLEY", "SURFER",
    ],
}


def normalize_phrase(text):
    """Uppercase and collapse all whitespace to single spaces."""
    return re.sub(r"\s+", " ", text.strip()).upper()


# ---------------------------------------------------------------------------
# Sound generation. All sounds are built programmatically as in-memory WAV
# bytes, so no audio files are needed in the repo.
# ---------------------------------------------------------------------------

def _tone(freq, duration, volume=0.3, decay=1.5):
    """A decaying sine tone."""
    n = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = (1 - t / duration) ** decay
        samples.append(int(volume * 32767 * env * math.sin(2 * math.pi * freq * t)))
    return samples


def _slide(f0, f1, duration, volume=0.3):
    """A sine tone whose frequency slides from f0 to f1."""
    n = int(SAMPLE_RATE * duration)
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = f0 + (f1 - f0) * (t / duration)
        phase += 2 * math.pi * f / SAMPLE_RATE
        env = 0.6 + 0.4 * (1 - t / duration)
        samples.append(int(volume * 32767 * env * math.sin(phase)))
    return samples


def _silence(duration):
    return [0] * int(SAMPLE_RATE * duration)


def _concat(*chunks):
    out = []
    for chunk in chunks:
        out.extend(chunk)
    return out


def _wav_bytes(samples):
    """Encode mono 16-bit PCM samples as WAV bytes."""
    buffer = io.BytesIO()
    buffer.write(b"RIFF")
    buffer.write(struct.pack("<I", 36 + len(samples) * 2))
    buffer.write(b"WAVE")
    buffer.write(b"fmt ")
    buffer.write(struct.pack("<I", 16))   # PCM format chunk size
    buffer.write(struct.pack("<H", 1))    # PCM format
    buffer.write(struct.pack("<H", 1))    # Mono
    buffer.write(struct.pack("<I", SAMPLE_RATE))
    buffer.write(struct.pack("<I", SAMPLE_RATE * 2))
    buffer.write(struct.pack("<H", 2))    # Block align
    buffer.write(struct.pack("<H", 16))   # Bits per sample
    buffer.write(b"data")
    buffer.write(struct.pack("<I", len(samples) * 2))
    for sample in samples:
        buffer.write(struct.pack("<h", sample))
    return buffer.getvalue()


def _tick_samples():
    """A short high-pitched click for the wheel."""
    duration = 0.06
    n = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 90)
        s = 0.25 * 32767 * env * (
            math.sin(2 * math.pi * 1800 * t)
            + 0.5 * math.sin(2 * math.pi * 2600 * t)
        )
        samples.append(int(s))
    return samples


class SoundBank:
    """All wheel-game sounds, generated once at start-up."""

    def __init__(self):
        self.sounds = {
            "tick": _wav_bytes(_tick_samples()),
            "cash": _wav_bytes(_concat(
                _tone(659.25, 0.12),   # E5
                _tone(783.99, 0.12),   # G5
                _tone(1046.5, 0.3),    # C6
            )),
            "bankrupt": _wav_bytes(_concat(
                _slide(600, 150, 0.9),
                _silence(0.05),
                _tone(110, 0.5, volume=0.25),
            )),
            "win": _wav_bytes(_concat(
                _tone(523.25, 0.16),   # C5
                _tone(659.25, 0.16),   # E5
                _tone(783.99, 0.16),   # G5
                _tone(1046.5, 0.5),    # C6
            )),
            "ding": _wav_bytes(_tone(880, 0.1)),
            "boop": _wav_bytes(_tone(220, 0.12, volume=0.25)),
            "turn": _wav_bytes(_concat(
                _tone(440, 0.08, volume=0.25),
                _tone(392, 0.12, volume=0.25),
            )),
        }

    def play(self, name, bell=True):
        """Play a sound; fall back to the system bell if no pygame."""
        if not SOUND_AVAILABLE:
            if bell:
                wx.Bell()
            return
        try:
            sound = pygame.mixer.Sound(io.BytesIO(self.sounds[name]))
            sound.play()
        except Exception:
            if bell:
                wx.Bell()


# ---------------------------------------------------------------------------
# Startup theme song. The one audio file the game plays from disk.
# Sounds/Theme Song 30 Seconds.mp3 is a 30-second trim taken from the
# start of Sounds/Theme Song.mp3 (about 3 minutes 5 seconds). The full
# song is kept in the repo untouched; the game only plays the trim.
# ---------------------------------------------------------------------------

THEME_SONG_FILE = "Theme Song 30 Seconds.mp3"
# Approved voice/music files in Sounds/ (copied in from Ashley's
# hear-first files). Clapping.mp3 and the 30-second theme were
# already in Sounds/.
ANNOUNCER_FILE = "Announcer Opening.mp3"
HOST_FILE = "Host Pat Sajak Welcome.mp3"
NEXT_SCENE_FILE = "Next Scene Groove.mp3"
BUY_VOWEL_BELL_FILE = "Buy Vowel Bell.mp3"
BUY_VOWEL_CHA_CHING_FILE = "Buy Vowel Cha Ching.mp3"
CLAPPING_FILE = "Clapping.mp3"
_THEME_PLAYED = False


def play_startup_theme():
    """Play the 30-second theme song once, when the window opens.

    Non-blocking, and it never stops the game starting: if pygame
    is missing, the mixer failed, or the file is missing, it just
    returns silently and the game opens with no theme. It plays on
    pygame.mixer.music (its own stream), so it does not clash with
    the generated sound effects, which use mixer.Sound. It plays
    once per run, does not loop, does not move focus, and does not
    auto-advance anything.
    """
    global _THEME_PLAYED
    if _THEME_PLAYED:
        return
    _THEME_PLAYED = True
    if not SOUND_AVAILABLE:
        return
    try:
        theme_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "Sounds", THEME_SONG_FILE)
        if not os.path.isfile(theme_path):
            return
        pygame.mixer.music.load(theme_path)
        pygame.mixer.music.play(loops=0)
    except Exception:
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Intro sequencer and file sounds (announcer, host, next scene, clapping,
# buy-a-vowel bell + cha-ching). These are methods on WheelFrame below,
# because the pygame.mixer.Sound objects must be kept alive in
# self._file_sounds while they play, and the intro timing uses a
# wx.Timer so nothing blocks the window. Timeline, from window open
# (theme starts at 0 seconds on pygame.mixer.music):
#   0.0 s  clapping, with the theme
#   2.0 s  announcer speaks over the theme (32.18 s, ends ~34.2 s)
#  30.0 s  clapping again, as the theme finishes
#  34.2 s  host Pat Sajak says welcome (65.75 s)
# After that the game waits: it never auto-starts, and Start Game
# is still pressed by hand. The next-scene groove plays in
# on_start_game, and the buy-a-vowel bell then cha-ching plays in
# _on_buy_letter for a vowel. If pygame or a file is missing, each
# step just skips silently and the game still opens.
# Delays in INTRO_STEPS are the wait after the previous step.
# ---------------------------------------------------------------------------

INTRO_STEPS = [
    (0, CLAPPING_FILE),        # 0.0 s: clapping with the theme
    (2000, ANNOUNCER_FILE),    # 2.0 s: announcer over the theme
    (28000, CLAPPING_FILE),    # 30.0 s: clapping again, theme ends
    (4200, HOST_FILE),         # 34.2 s: host Pat Sajak welcomes
]


# ---------------------------------------------------------------------------
# Game logic. No wx, no sound: pure state, driven by the GUI frame.
# ---------------------------------------------------------------------------

class WheelGame:
    def __init__(self):
        self.players = []           # [{"name": str, "bank": int}, ...]
        self.current = 0
        self.spun = False           # has the current player spun this turn
        self.must_pass = False      # bankrupt / bankruptcy / wrong solve
        self.game_over = False
        self.winner = None          # player index, or None
        self.category = ""
        self.phrase = ""            # uppercase, single spaces
        self.positions_revealed = []  # one bool per character (spaces: True)
        self.letters_on_board = set()  # letters currently visible
        self.spins = 0
        self.letters_bought = 0
        self.solves_attempted = 0

    def in_game(self):
        return bool(self.players)

    def start_game(self, names):
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        self.players = [{"name": n, "bank": 0} for n in names]
        self.current = 0
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.category = category
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0
        self.solves_attempted = 0

    def hidden_counts(self):
        """Count hidden consonants and vowels in the phrase."""
        consonants = vowels = 0
        for ch, rev in zip(self.phrase, self.positions_revealed):
            if ch == " " or rev:
                continue
            if ch in VOWELS:
                vowels += 1
            else:
                consonants += 1
        return consonants, vowels

    def state(self):
        """One of: none, over, must_pass, revealed, not_spun, spun."""
        if not self.in_game():
            return "none"
        if self.game_over:
            return "over"
        if self.must_pass:
            return "must_pass"
        c, v = self.hidden_counts()
        if c == 0 and v == 0:
            return "revealed"
        if not self.spun:
            return "not_spun"
        return "spun"

    def spin(self):
        """Spin the wheel. Returns (kind, value) where kind is
        'dollars' or 'special'."""
        self.spins += 1
        space = random.choice(WHEEL_SPACES)
        if isinstance(space, str):
            # Bankrupt or Bankruptcy: wipe the bank, turn must pass.
            self.players[self.current]["bank"] = 0
            self.spun = True
            self.must_pass = True
            return ("special", space)
        self.players[self.current]["bank"] += space
        self.spun = True
        return ("dollars", space)

    def _reveal(self, letter):
        count = 0
        for i, ch in enumerate(self.phrase):
            if ch == letter and not self.positions_revealed[i]:
                self.positions_revealed[i] = True
                count += 1
        self.letters_on_board.add(letter)
        return count

    def buy_consonant(self, letter):
        """Buy a consonant for $250. Returns number of letters revealed."""
        self.players[self.current]["bank"] -= 250
        self.letters_bought += 1
        return self._reveal(letter)

    def buy_vowel(self, letter):
        """Buy a vowel for $100. Returns number of letters revealed."""
        self.players[self.current]["bank"] -= 100
        self.letters_bought += 1
        return self._reveal(letter)

    def attempt_solve(self, text):
        """Try to solve the phrase. Returns True on a win."""
        self.solves_attempted += 1
        if normalize_phrase(text) == self.phrase:
            self.game_over = True
            self.winner = self.current
            return True
        # Wrong solve: the turn passes, but the money is kept.
        self.must_pass = True
        return False

    def pass_turn(self):
        if self.game_over:
            return
        self.current = (self.current + 1) % len(self.players)
        self.spun = False
        self.must_pass = False


# ---------------------------------------------------------------------------
# Small modal dialogs (native controls, Enter to confirm).
# ---------------------------------------------------------------------------

class LetterDialog(wx.Dialog):
    """Ask for one letter: a consonant or a vowel."""

    def __init__(self, parent, kind):
        self.kind = kind
        super().__init__(parent, title="Buy a " + kind,
                         style=wx.DEFAULT_DIALOG_STYLE)
        self.SetName("Buy a " + kind + " dialog")
        sizer = wx.BoxSizer(wx.VERTICAL)
        if kind == "consonant":
            prompt = ("Type one consonant (any letter except A, E, I, O, U). "
                      "Cost: $250.")
        else:
            prompt = "Type one vowel: A, E, I, O, or U. Cost: $100."
        label = wx.StaticText(self, label=prompt)
        label.SetName("Letter instructions")
        sizer.Add(label, 0, wx.ALL, 10)
        self.field = wx.TextCtrl(self, size=(140, -1), style=wx.TE_PROCESS_ENTER)
        self.field.SetMaxLength(1)
        self.field.SetName("Letter to buy")
        sizer.Add(self.field, 0, wx.ALL, 10)
        buttons = self.CreateButtonSizer(wx.OK | wx.CANCEL)
        sizer.Add(buttons, 0, wx.ALL, 10)
        self.SetSizer(sizer)
        self.Fit()
        self.field.Bind(wx.EVT_TEXT_ENTER, self.on_enter)
        self.Bind(wx.EVT_BUTTON, self.on_ok, id=wx.ID_OK)

    def _valid(self):
        val = self.field.GetValue().strip().upper()
        ok = len(val) == 1 and val.isalpha()
        if self.kind == "consonant":
            ok = ok and val not in VOWELS
        else:
            ok = ok and val in VOWELS
        return ok, val

    def on_enter(self, event):
        ok, val = self._valid()
        if ok:
            self.field.SetValue(val)
            self.EndModal(wx.ID_OK)
        else:
            self.field.SelectAll()
            self.field.SetFocus()

    def on_ok(self, event):
        ok, val = self._valid()
        if ok:
            self.field.SetValue(val)
            self.EndModal(wx.ID_OK)
        else:
            self.field.SelectAll()
            self.field.SetFocus()

    def open(self):
        """Show the dialog modally. Returns the letter, or None if cancelled."""
        self.field.SetValue("")
        self.field.SetFocus()
        if self.ShowModal() == wx.ID_OK:
            return self.field.GetValue().strip().upper()
        return None


class SolveDialog(wx.Dialog):
    """Ask for the full phrase."""

    def __init__(self, parent):
        super().__init__(parent, title="Solve the Phrase",
                         style=wx.DEFAULT_DIALOG_STYLE)
        self.SetName("Solve the phrase dialog")
        sizer = wx.BoxSizer(wx.VERTICAL)
        label = wx.StaticText(self, label="Type the whole phrase. "
                                          "Use spaces between words.")
        label.SetName("Solve instructions")
        sizer.Add(label, 0, wx.ALL, 10)
        self.field = wx.TextCtrl(self, size=(380, -1), style=wx.TE_PROCESS_ENTER)
        self.field.SetName("Your solution")
        sizer.Add(self.field, 0, wx.ALL, 10)
        buttons = self.CreateButtonSizer(wx.OK | wx.CANCEL)
        sizer.Add(buttons, 0, wx.ALL, 10)
        self.SetSizer(sizer)
        self.Fit()
        self.field.Bind(wx.EVT_TEXT_ENTER, self.on_enter)
        self.Bind(wx.EVT_BUTTON, self.on_ok, id=wx.ID_OK)

    def _valid(self):
        return bool(self.field.GetValue().strip())

    def on_enter(self, event):
        if self._valid():
            self.EndModal(wx.ID_OK)
        else:
            self.field.SetFocus()

    def on_ok(self, event):
        if self._valid():
            self.EndModal(wx.ID_OK)
        else:
            self.field.SetFocus()

    def open(self):
        """Show the dialog modally. Returns the phrase, or None if cancelled."""
        self.field.SetValue("")
        self.field.SetFocus()
        if self.ShowModal() == wx.ID_OK:
            return self.field.GetValue().strip()
        return None


# ---------------------------------------------------------------------------
# Main window.
# ---------------------------------------------------------------------------

HELP_TEXT = """AUDIO WHEEL OF FORTUNE - HELP

Setup:
- Choose how many players (1 to 3) and press Start Game.
- The program picks a category and a phrase. Hidden letters are
  shown as underscores.

On your turn:
- Spin the Wheel: 24 spaces with dollar amounts, plus Bankrupt and
  Bankruptcy. A dollar amount is added to your bank.
- Bankrupt or Bankruptcy: you lose your whole bank and must pass
  the turn.
- After a money spin you may:
  - Buy a Consonant for $250
  - Buy a Vowel for $100
  - Spin the Wheel again
  - Solve the Phrase
  - Give Up (pass the turn)
- A letter you buy appears in the phrase if it is in it. If it is
  not in the phrase, you lose the money. You cannot buy a letter
  that is already on the board.
- You may also Solve the Phrase or Give Up at any time.
- A wrong guess at the phrase passes your turn. You keep your money.
- Solving the phrase correctly wins the game. You keep your bank.
- When every letter is revealed, you can only Solve or Give Up.

Sounds:
- The theme song plays once when the window opens, for 30 seconds.
  Clapping plays with the theme and again when it finishes, the
  announcer speaks over the theme, then host Pat Sajak says
  welcome. The game waits for you to press Start Game.
- The 15-second next-scene groove plays when the game starts.
- Buying a vowel ($100) plays a soft bell, then a cash-register
  cha-ching.
- Tick-tick-tick while the wheel spins and slows down.
- A cash jingle for a money amount.
- A sad slide for Bankrupt or Bankruptcy.
- A ding for a letter found, a low boop for a letter not found.
- A two-note blip when the turn passes.
- A fanfare when the game is won.
- Sound is only extra feedback; everything is written as text too.
- If pygame is not installed, the program uses the system beep and
  the spin ticks stay silent.

Keyboard:
- Tab and Shift+Tab move between controls in order.
- Enter in the letter box or the phrase box confirms it.
- No mouse is needed.
"""


class WheelFrame(wx.Frame):
    """One window: setup area, game area, action buttons, feedback."""

    def __init__(self):
        super().__init__(
            parent=None,
            title="Audio Wheel of Fortune - NVDA Friendly",
            size=(720, 820),
        )
        self.SetName("Audio Wheel of Fortune window")

        self.game = WheelGame()
        self.sound = SoundBank()
        self.feedback_history = []
        self.spinning = False
        self.spin_result = None       # (kind, value) from the last spin
        self.spin_bank_before = 0
        self.spin_tick = 0
        self.spin_total_ticks = 22
        self.spin_base_interval = 90
        self.spin_accel = 18
        self.spin_timer = wx.Timer(self)
        self.spin_timer.Bind(wx.EVT_TIMER, self.on_spin_tick)

        # Intro sequencer (theme + clapping + announcer + host).
        # File sounds are kept in _file_sounds so pygame does not
        # drop them while they play; delayed calls are kept in
        # _delayed_calls for the same reason.
        self._file_sounds = {}
        self._delayed_calls = []
        self.intro_timer = wx.Timer(self)
        self.intro_timer.Bind(wx.EVT_TIMER, self.on_intro_tick)
        self.intro_step = 0
        self.intro_started = False

        panel = wx.Panel(self)
        panel.SetName("Wheel of Fortune main panel")
        sizer = wx.BoxSizer(wx.VERTICAL)

        # --- Welcome (plain text, read by NVDA) ---
        intro = wx.StaticText(
            panel,
            label="Welcome to Audio Wheel of Fortune. Choose the number "
                  "of players and press Start Game. A category and a "
                  "phrase are picked, and players take turns spinning, "
                  "buying letters, and solving.",
        )
        intro.Wrap(680)
        intro.SetName("Welcome message")
        sizer.Add(intro, 0, wx.ALL | wx.EXPAND, 8)

        # --- Setup: player count + names ---
        setup_label = wx.StaticText(panel, label="Setup:")
        setup_label.SetName("Setup section label")
        sizer.Add(setup_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.players_box = wx.RadioBox(
            panel,
            label="Number of players",
            choices=["1 player", "2 players", "3 players"],
            majorDimension=1,
            style=wx.RA_SPECIFY_ROWS,
        )
        self.players_box.SetName("Number of players")
        self.players_box.SetSelection(2)  # 3 players by default
        self.players_box.Bind(wx.EVT_RADIOBOX, self.on_player_count_changed)
        sizer.Add(self.players_box, 0, wx.ALL | wx.EXPAND, 8)

        self.name_ctrls = []
        for i in range(3):
            row = wx.BoxSizer(wx.HORIZONTAL)
            name_label = wx.StaticText(panel, label=f"Player {i + 1} name:")
            name_label.SetName(f"Player {i + 1} name label")
            row.Add(name_label, 0, wx.ALIGN_CENTER_VERTICAL)
            name_ctrl = wx.TextCtrl(panel, value=f"Player {i + 1}",
                                    size=(200, -1))
            name_ctrl.SetName(f"Player {i + 1} name")
            row.Add(name_ctrl, 1, wx.EXPAND | wx.LEFT, 8)
            self.name_ctrls.append(name_ctrl)
            sizer.Add(row, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.start_button = wx.Button(panel, label="&Start Game")
        self.start_button.SetName("Start Game")
        self.start_button.SetToolTip(
            "Start a new game with the chosen players."
        )
        self.start_button.Bind(wx.EVT_BUTTON, self.on_start_game)
        sizer.Add(self.start_button, 0, wx.ALL, 8)
        self._apply_name_enabling()

        # --- Game area: category, phrase, turn, letters, banks ---
        game_label = wx.StaticText(panel, label="Game:")
        game_label.SetName("Game section label")
        sizer.Add(game_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.category_label = wx.StaticText(
            panel, label="Category: (game not started)")
        self.category_label.SetName("Category")
        sizer.Add(self.category_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.phrase_label = wx.StaticText(panel, label="", size=(680, 34))
        self.phrase_label.SetName("Phrase")
        self.phrase_font = wx.Font(16, wx.FONTFAMILY_TELETYPE,
                                   wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        self.phrase_label.SetFont(self.phrase_font)
        sizer.Add(self.phrase_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.turn_label = wx.StaticText(panel, label="Turn: (no game)")
        self.turn_label.SetName("Current turn and bank")
        sizer.Add(self.turn_label, 0, wx.LEFT | wx.RIGHT, 8)

        self.letters_label = wx.StaticText(panel, label="Letters still hidden: -")
        self.letters_label.SetName("Letters still hidden")
        sizer.Add(self.letters_label, 0, wx.LEFT | wx.RIGHT, 8)

        self.banks_label = wx.StaticText(panel, label="Banks: -")
        self.banks_label.SetName("All player banks")
        sizer.Add(self.banks_label, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        # --- Action buttons (logical tab order) ---
        self.spin_button = wx.Button(panel, label="&Spin the Wheel")
        self.spin_button.SetName("Spin the Wheel")
        self.spin_button.SetToolTip("Spin the wheel.")
        self.spin_button.Bind(wx.EVT_BUTTON, self.on_spin)
        sizer.Add(self.spin_button, 0, wx.ALL, 8)

        self.buy_c_button = wx.Button(panel, label="Buy a &Consonant ($250)")
        self.buy_c_button.SetName("Buy a Consonant")
        self.buy_c_button.SetToolTip(
            "Buy a consonant for $250. Only after a money spin."
        )
        self.buy_c_button.Bind(wx.EVT_BUTTON, self.on_buy_consonant)
        sizer.Add(self.buy_c_button, 0, wx.ALL, 8)

        self.buy_v_button = wx.Button(panel, label="Buy a &Vowel ($100)")
        self.buy_v_button.SetName("Buy a Vowel")
        self.buy_v_button.SetToolTip(
            "Buy a vowel for $100. Only after a money spin."
        )
        self.buy_v_button.Bind(wx.EVT_BUTTON, self.on_buy_vowel)
        sizer.Add(self.buy_v_button, 0, wx.ALL, 8)

        self.solve_button = wx.Button(panel, label="&Solve the Phrase")
        self.solve_button.SetName("Solve the Phrase")
        self.solve_button.SetToolTip(
            "Type the whole phrase to win the game."
        )
        self.solve_button.Bind(wx.EVT_BUTTON, self.on_solve)
        sizer.Add(self.solve_button, 0, wx.ALL, 8)

        self.pass_button = wx.Button(panel, label="Give &Up (Pass Turn)")
        self.pass_button.SetName("Give Up")
        self.pass_button.SetToolTip(
            "Pass the turn to the next player."
        )
        self.pass_button.Bind(wx.EVT_BUTTON, self.on_pass)
        sizer.Add(self.pass_button, 0, wx.ALL, 8)

        # --- New Game / Help / Save / Quit ---
        self.new_game_button = wx.Button(panel, label="&New Game")
        self.new_game_button.SetName("New Game")
        self.new_game_button.SetToolTip(
            "After the game ends, set up and start a new game."
        )
        self.new_game_button.Bind(wx.EVT_BUTTON, self.on_new_game)
        sizer.Add(self.new_game_button, 0, wx.ALL, 8)
        self.new_game_button.Disable()

        self.help_button = wx.Button(panel, label="&Help")
        self.help_button.SetName("Help")
        self.help_button.Bind(wx.EVT_BUTTON, self.on_help)
        sizer.Add(self.help_button, 0, wx.ALL, 8)

        self.save_button = wx.Button(panel, label="&Save Results")
        self.save_button.SetName("Save Results")
        self.save_button.SetToolTip(
            "Save the game summary to a timestamped text file."
        )
        self.save_button.Bind(wx.EVT_BUTTON, self.on_save_results)
        sizer.Add(self.save_button, 0, wx.ALL, 8)
        self.save_button.Disable()

        self.quit_button = wx.Button(panel, label="&Quit")
        self.quit_button.SetName("Quit")
        self.quit_button.SetToolTip(
            "Save the game summary if there is a game, then close."
        )
        self.quit_button.Bind(wx.EVT_BUTTON, self.on_quit)
        sizer.Add(self.quit_button, 0, wx.ALL, 8)

        # --- Feedback: focusable, read-only, plain text ---
        feedback_label = wx.StaticText(
            panel, label="Feedback and results:")
        feedback_label.SetName("Feedback and results label")
        sizer.Add(feedback_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        self.feedback_ctrl = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP,
        )
        self.feedback_ctrl.SetName("Feedback and results")
        sizer.Add(self.feedback_ctrl, 1, wx.ALL | wx.EXPAND, 8)

        panel.SetSizer(sizer)
        self.Centre()

        self.set_feedback(
            "Welcome to Audio Wheel of Fortune.\n"
            "Choose the number of players and press Start Game."
        )
        self.update_all()

    # ---------- helpers ----------

    def set_feedback(self, message):
        self.feedback_history = [message]
        self.feedback_ctrl.SetValue(message)

    def append_feedback(self, message):
        """Add a message, keeping only the last 8 in the box."""
        self.feedback_history.append(message)
        if len(self.feedback_history) > 8:
            self.feedback_history = self.feedback_history[-8:]
        self.feedback_ctrl.SetValue("\n\n".join(self.feedback_history))

    # ---------- file sounds (announcer, host, next scene, clapping) ----------

    def _play_file_sound(self, filename):
        """Play one file from Sounds/ on a mixer.Sound channel.

        Voice/music files play on Sound channels, so they can
        overlap the theme, which is on pygame.mixer.music. Returns
        True if it started, False if pygame or the file is missing.
        Missing files fail silently: the game still works, with
        no sound for that step.
        """
        if not SOUND_AVAILABLE:
            return False
        try:
            path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "Sounds", filename)
            if not os.path.isfile(path):
                return False
            sound = pygame.mixer.Sound(path)
            self._file_sounds[filename] = sound
            sound.play()
            return True
        except Exception:
            return False

    def start_intro_sequence(self):
        """Start the intro: clapping, announcer, clapping, host.

        Non-blocking: a one-shot wx.Timer steps through
        INTRO_STEPS. Call once, after play_startup_theme(), from
        main(). Does nothing if pygame is missing or if it has
        already started. Never auto-starts the game.
        """
        if self.intro_started or not SOUND_AVAILABLE:
            return
        self.intro_started = True
        self.intro_step = 0
        delay, _filename = INTRO_STEPS[0]
        self.intro_timer.Start(delay if delay > 0 else 1, oneShot=True)

    def on_intro_tick(self, event):
        """Play the current intro step, then schedule the next."""
        if self.intro_step >= len(INTRO_STEPS):
            self.intro_timer.Stop()
            return
        _delay, filename = INTRO_STEPS[self.intro_step]
        self._play_file_sound(filename)
        self.intro_step += 1
        if self.intro_step < len(INTRO_STEPS):
            next_delay = INTRO_STEPS[self.intro_step][0]
            self.intro_timer.Start(
                next_delay if next_delay > 0 else 1, oneShot=True)
        else:
            self.intro_timer.Stop()

    def _play_buy_vowel_sounds(self):
        """Buy-a-vowel sounds: soft bell now, cha-ching after it.

        The bell is 1.6 seconds, so the cha-ching is scheduled
        1600 ms later with wx.CallLater (non-blocking).
        """
        self._play_file_sound(BUY_VOWEL_BELL_FILE)
        call = wx.CallLater(
            1600, self._play_file_sound, BUY_VOWEL_CHA_CHING_FILE)
        self._delayed_calls.append(call)

    def phrase_display(self):
        """The phrase with hidden letters as underscores."""
        g = self.game
        words = []
        current = []
        for ch, rev in zip(g.phrase, g.positions_revealed):
            if ch == " ":
                if current:
                    words.append(" ".join(current))
                    current = []
            else:
                current.append(ch if rev else "_")
        if current:
            words.append(" ".join(current))
        return "   ".join(words)

    def _apply_name_enabling(self):
        count = self.players_box.GetSelection()
        for i, ctrl in enumerate(self.name_ctrls):
            if count is None or i <= count:
                ctrl.Enable()
            else:
                ctrl.Disable()

    def _set_setup_enabled(self, enabled):
        self.players_box.Enable(enabled)
        self.start_button.Enable(enabled)
        if enabled:
            self._apply_name_enabling()
        else:
            for ctrl in self.name_ctrls:
                ctrl.Disable()

    def _set_actions_enabled(self, enabled):
        for b in (self.spin_button, self.buy_c_button, self.buy_v_button,
                  self.solve_button, self.pass_button):
            if enabled:
                b.Enable()
            else:
                b.Disable()

    def update_all(self):
        """Refresh every label and button state from the game state."""
        g = self.game
        if not g.in_game():
            self.category_label.SetLabel("Category: (game not started)")
            self.phrase_label.SetLabel("")
            self.turn_label.SetLabel("Turn: (no game)")
            self.letters_label.SetLabel("Letters still hidden: -")
            self.banks_label.SetLabel("Banks: -")
            self._set_actions_enabled(False)
            self.new_game_button.Disable()
            self.save_button.Disable()
            return

        cur = g.players[g.current]
        c, v = g.hidden_counts()
        self.category_label.SetLabel("Category: " + g.category)
        self.phrase_label.SetLabel(self.phrase_display())
        self.turn_label.SetLabel(
            f"Turn: {cur['name']}.  Bank: ${cur['bank']}")
        self.letters_label.SetLabel(
            f"Letters still hidden: {c + v} ({c} consonant, {v} vowel)")
        self.banks_label.SetLabel(
            "Banks: " + "   ".join(
                f"{p['name']}: ${p['bank']}" for p in g.players))

        self.new_game_button.Disable()
        self.save_button.Enable()
        if self.spinning:
            # While the wheel is spinning nothing may be pressed.
            self._set_actions_enabled(False)
            return

        st = g.state()
        self._set_actions_enabled(False)
        if st == "over":
            self.new_game_button.Enable()
        elif st == "must_pass":
            self.pass_button.Enable()
        elif st == "revealed":
            self.solve_button.Enable()
            self.pass_button.Enable()
        elif st == "not_spun":
            self.spin_button.Enable()
            self.solve_button.Enable()
            self.pass_button.Enable()
        else:  # st == "spun"
            self.spin_button.Enable()
            self.solve_button.Enable()
            self.pass_button.Enable()
            if cur["bank"] >= 250 and c > 0:
                self.buy_c_button.Enable()
            if cur["bank"] >= 100 and v > 0:
                self.buy_v_button.Enable()

    # ---------- dialogs ----------

    def _ask_letter(self, kind):
        dlg = LetterDialog(self, kind)
        letter = dlg.open()
        dlg.Destroy()
        return letter

    def _ask_phrase(self):
        dlg = SolveDialog(self)
        text = dlg.open()
        dlg.Destroy()
        return text

    # ---------- setup / game flow ----------

    def on_player_count_changed(self, event):
        self._apply_name_enabling()
        event.Skip()

    def on_start_game(self, event):
        count = self.players_box.GetSelection()
        if count < 0:
            count = 2
        count += 1
        names = []
        for i, ctrl in enumerate(self.name_ctrls):
            value = ctrl.GetValue().strip()
            names.append(value if value else f"Player {i + 1}")
        names = names[:count]

        self.spin_timer.Stop()
        self.spinning = False
        self.game.start_game(names)
        # Next scene: the approved 15-second nice groove plays
        # when the game starts (a new scene/category begins).
        self._play_file_sound(NEXT_SCENE_FILE)
        self._set_setup_enabled(False)
        plural = "s" if count > 1 else ""
        first = self.game.players[0]
        self.set_feedback(
            f"Game started! {count} player{plural}.\n"
            f"Category: {self.game.category}.\n"
            f"It is {first['name']}'s turn. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        self.spin_button.SetFocus()

    def on_spin(self, event):
        if self.spinning:
            return
        if self.game.state() not in ("not_spun", "spun"):
            return
        player = self.game.players[self.game.current]
        self.spin_bank_before = player["bank"]
        self.spin_result = self.game.spin()
        self.spin_tick = 0
        if SOUND_AVAILABLE:
            # ~6.5 seconds: ticks slow down as the wheel stops.
            self.spin_total_ticks = 22
        else:
            # No sound: a short, quiet spin instead.
            self.spin_total_ticks = 12
        self.spinning = True
        self.append_feedback("Spinning the wheel...")
        self.update_all()
        self.spin_timer.Start(self.spin_base_interval)

    def on_spin_tick(self, event):
        self.spin_tick += 1
        if SOUND_AVAILABLE:
            self.sound.play("tick", bell=False)
        if self.spin_tick >= self.spin_total_ticks:
            self.spin_timer.Stop()
            self.spinning = False
            self._announce_spin_result()
        else:
            if SOUND_AVAILABLE:
                interval = (self.spin_base_interval
                            + self.spin_accel * self.spin_tick)
            else:
                interval = 180
            self.spin_timer.Start(interval)

    def _announce_spin_result(self):
        kind, value = self.spin_result
        player = self.game.players[self.game.current]
        if kind == "dollars":
            self.sound.play("cash")
            self.append_feedback(
                f"Spin: ${value}! {player['name']} now has "
                f"${player['bank']}."
            )
            c, v = self.game.hidden_counts()
            if c == 0 and v == 0:
                self.append_feedback(
                    "Every letter is now revealed. "
                    "You can Solve the Phrase or Give Up."
                )
                self.solve_button.SetFocus()
            else:
                if player["bank"] < 250 and player["bank"] < 100:
                    self.append_feedback(
                        "You can: Spin again, Solve the Phrase, or "
                        "Give Up."
                    )
                else:
                    self.append_feedback(
                        "You can: Spin again, Buy a Consonant, Buy a "
                        "Vowel, Solve the Phrase, or Give Up."
                    )
                self.spin_button.SetFocus()
        else:
            self.sound.play("bankrupt")
            self.append_feedback(
                f"{value}! {player['name']}'s bank is now $0. "
                "The turn must pass.\n"
                "Press Give Up to pass to the next player."
            )
            self.pass_button.SetFocus()
        self.update_all()

    def on_buy_consonant(self, event):
        self._on_buy_letter("consonant")

    def on_buy_vowel(self, event):
        self._on_buy_letter("vowel")

    def _on_buy_letter(self, kind):
        g = self.game
        if g.state() != "spun":
            return
        player = g.players[g.current]
        letter = self._ask_letter(kind)
        if letter is None:
            return  # cancelled
        if kind == "consonant":
            if letter in VOWELS:
                self.append_feedback(
                    f"{letter} is a vowel. Use Buy a Vowel instead.")
                self.buy_c_button.SetFocus()
                return
            if letter in g.letters_on_board:
                self.append_feedback(
                    f"The letter {letter} is already on the board. "
                    "Choose another consonant.")
                self.buy_c_button.SetFocus()
                return
            count = g.buy_consonant(letter)
            cost = 250
            focus_button = self.buy_c_button
        else:
            if letter not in VOWELS:
                self.append_feedback(
                    f"{letter} is not a vowel (A, E, I, O, U). "
                    "Use Buy a Consonant instead.")
                self.buy_v_button.SetFocus()
                return
            if letter in g.letters_on_board:
                self.append_feedback(
                    f"The letter {letter} is already on the board. "
                    "Choose another vowel.")
                self.buy_v_button.SetFocus()
                return
            count = g.buy_vowel(letter)
            cost = 100
            # Buy a vowel ($100, unchanged): soft bell, then the
            # cash-register cha-ching 1.6 seconds later.
            self._play_buy_vowel_sounds()
            focus_button = self.buy_v_button

        if count > 0:
            self.sound.play("ding")
            plural = "s" if count > 1 else ""
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                f"{player['name']} now has ${player['bank']}."
            )
        else:
            self.sound.play("boop")
            self.append_feedback(
                f"{letter}: sorry, there is no {letter} in the phrase. "
                f"You spent ${cost}. {player['name']} now has "
                f"${player['bank']}."
            )
        self.update_all()
        focus_button.SetFocus()

    def on_solve(self, event):
        g = self.game
        if g.state() == "over":
            return
        text = self._ask_phrase()
        if text is None:
            return  # cancelled
        if g.attempt_solve(text):
            self.sound.play("win")
            winner = g.players[g.winner]
            self.append_feedback(
                f"SOLVED! {winner['name']} wins the game with "
                f"${winner['bank']}!\n"
                f"The phrase was: {g.phrase}\n"
                f"Category: {g.category}\n"
                "Press New Game to play again, or Save Results."
            )
            self.update_all()
            self.new_game_button.SetFocus()
        else:
            self.sound.play("boop")
            player = g.players[g.current]
            self.append_feedback(
                "Sorry, that is not the phrase. The turn passes. "
                f"{player['name']} keeps ${player['bank']}.\n"
                "Press Give Up to pass to the next player."
            )
            self.update_all()
            self.pass_button.SetFocus()

    def on_pass(self, event):
        g = self.game
        if g.state() == "over" or self.spinning:
            return
        g.pass_turn()
        self.sound.play("turn")
        player = g.players[g.current]
        c, v = g.hidden_counts()
        if c == 0 and v == 0:
            options = ("Every letter is revealed. You can Solve the "
                       "Phrase or Give Up.")
            focus_button = self.solve_button
        else:
            options = ("You can: Spin the Wheel, Solve the Phrase, or "
                       "Give Up.")
            focus_button = self.spin_button
        self.append_feedback(
            f"Now it is {player['name']}'s turn. {player['name']} has "
            f"${player['bank']}. {options}"
        )
        self.update_all()
        focus_button.SetFocus()

    def on_new_game(self, event):
        self.spin_timer.Stop()
        self.spinning = False
        self.game = WheelGame()
        self._set_setup_enabled(True)
        self.set_feedback(
            "New game ready. Choose the number of players and press "
            "Start Game."
        )
        self.update_all()
        self.start_button.SetFocus()

    # ---------- help / save / quit ----------

    def on_help(self, event):
        self.set_feedback(HELP_TEXT)

    def _save_game(self):
        g = self.game
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"wheel_of_fortune_results_{timestamp}.txt"
        filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                filename)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("AUDIO WHEEL OF FORTUNE RESULTS\n")
                f.write("=" * 50 + "\n")
                f.write(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Players: {len(g.players)}\n")
                for p in g.players:
                    f.write(f"  {p['name']}: ${p['bank']}\n")
                f.write(f"\nCategory: {g.category}\n")
                f.write(f"Phrase: {g.phrase}\n")
                if g.game_over:
                    winner = g.players[g.winner]
                    f.write(f"Result: {winner['name']} solved the phrase "
                            f"and won the game with ${winner['bank']}.\n")
                else:
                    f.write("Result: Game not finished.\n")
                f.write(f"Spins: {g.spins}\n")
                f.write(f"Letters bought: {g.letters_bought}\n")
                f.write(f"Solves attempted: {g.solves_attempted}\n")
            return filepath
        except Exception:
            return None

    def on_save_results(self, event):
        g = self.game
        if not g.in_game():
            self.set_feedback("There is no game to save yet.")
            return
        filepath = self._save_game()
        if filepath:
            self.set_feedback(
                f"Game summary saved to: {os.path.basename(filepath)}")
        else:
            self.set_feedback(
                "Error saving. Check that you can write to the program "
                "folder, then try Save Results again."
            )

    def on_quit(self, event):
        if self.game.in_game():
            filepath = self._save_game()
            if filepath:
                wx.MessageBox(
                    f"Game summary saved to:\n{os.path.basename(filepath)}\n\n"
                    "Thank you for playing Audio Wheel of Fortune!",
                    "Game summary saved",
                    wx.OK | wx.ICON_INFORMATION,
                )
            else:
                wx.MessageBox(
                    "The game summary could not be saved. Check that you "
                    "can write to the program folder.\n\n"
                    "Thank you for playing Audio Wheel of Fortune!",
                    "Summary not saved",
                    wx.OK | wx.ICON_INFORMATION,
                )
        self.Close(True)


def main():
    app = wx.App(False)
    frame = WheelFrame()
    frame.Show(True)
    play_startup_theme()
    frame.start_intro_sequence()
    app.MainLoop()


if __name__ == "__main__":
    main()
