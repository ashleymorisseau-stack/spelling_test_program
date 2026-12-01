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
  Intro order, when the window opens, as Ashley confirmed:
  chant first, then the theme song, then the announcer, with
  clapping while the announcer is talking, then clapping
  after, then the host Pat Sajak, then the game waits for
  Start Game. The audience chant is Sounds/chant.mp3
  (3.4 seconds). The game does NOT auto-start after the
  intro; Ashley, the contestant, presses Start Game herself,
  The Next Scene Groove was removed at Ashley's request
  and does not play anywhere in the game. Buying a vowel plays a soft bell, then a
  cash-register cha-ching. A vowel costs $100; a consonant
  costs $250. Solving plays Sounds/Solve Music.mp3
  (23 seconds) when the Solve the Phrase dialog opens.
  Sounds/Puzzle.mp3 (1.6 seconds) plays when the puzzle
  is in play: once when Start Game puts the puzzle board
  up, as the cue that the puzzle is up for play. It is
  not used for solving (that is Solve Music). Spinning the wheel
  plays Sounds/wheel.mp3 (6.49 seconds, the same length
  as the ~6.5 second spin) when Spin the Wheel is pressed;
  the generated tick sounds are kept only as a fallback
  if that file fails to play. Sounds/Wheel2.mp3 is in
  Sounds/ but is not wired to anything here; it is an
  alternate wheel sound, and no use for it is guessed.
  File sounds (clapping, chant, announcer, host, next scene,
  buy-a-vowel, solve music, puzzle, wheel) are played as
  WAV files when a WAV copy sits
  next to the MP3 in Sounds/ (for example Clapping.wav next
  to Clapping.mp3). WAV is the format pygame.mixer.Sound
  supports reliably on Windows; MP3 through mixer.Sound is
  only supported on some pygame builds, while MP3 through
  mixer.music (the theme) works. That split is why Ashley
  heard the theme but not the clapping or announcer: the
  theme uses mixer.music, the others used mixer.Sound with
  MP3s, and a failed Sound load was swallowed silently.
  The game now tries the WAV first, then the MP3, and if a
  sound still fails it says so in the feedback area instead
  of staying silent about it.
  The Solve the Phrase dialog shows the category and the
  board (revealed letters, underscores for hidden letters)
  and has a "Hear the board" button. That button first tries
  Pat Sajak's Fish Audio voice: it sends the board text to
  Fish Audio and plays Pat reading it. That needs a Fish
  Audio key, read only from a local file called
  fish_audio_key.txt in the game folder, or from the
  FISH_AUDIO_API_KEY environment variable. The key is never
  written into the game, never logged, and never pushed to
  GitHub (fish_audio_key.txt is in .gitignore). If the key
  file is missing, or there is no internet, or Fish Audio
  does not answer, the button falls back to the built-in
  Windows voice (System.Speech, no API key, no network),
  and says so in the feedback area. The board reading never
  says the hidden letters, so it never gives the answer away.

How to play (classic rules, simplified for audio):
- 1 to 3 players. Start Game begins with a toss-up for $1,000:
  letters appear one at a time, buzz in when you know it, type
  the whole phrase. A correct toss-up wins $1,000 and that
  player starts the main game. A wrong toss-up locks that
  player out of the toss-up only.
- Then a category and a phrase are chosen for the main game.
  Pat reads the board out loud automatically whenever it
  changes, so you do not have to ask him. The Hear the Board
  button is still there if you want him to read it again.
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
import json
import math
import os
import random
import re
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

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
    # 16 channels, not pygame's default 8: long file sounds
    # (announcer 32 s, host 66 s, solve music 23 s) stay
    # playing while later sounds start, so a later sound
    # must not be dropped for "no free mixer channel".
    pygame.mixer.set_num_channels(16)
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


def describe_board(category, phrase, positions_revealed):
    """Speech-friendly text for the board, for the Solve dialog.

    Only revealed letters are named; hidden letters are called
    "blank". The hidden answer is NEVER included, so reading
    the board cannot give the game away.
    Example: phrase "GOLDEN RETRIEVER" with G, O, D, E, N
    revealed in word 1 gives "Category: Animals. The phrase
    has 2 words. Word 1: G, O, blank, D, E, N. Word 2: blank,
    blank, blank, blank, blank, blank, blank, blank, blank.
    9 letters still hidden."
    """
    words = []
    current = []
    for ch, rev in zip(phrase, positions_revealed):
        if ch == " ":
            if current:
                words.append(current)
                current = []
        else:
            current.append(ch if rev else "blank")
    if current:
        words.append(current)
    word_word = "word" if len(words) == 1 else "words"
    parts = [f"Category: {category}.",
             f"The phrase has {len(words)} {word_word}."]
    for i, word in enumerate(words, 1):
        parts.append(f"Word {i}: " + ", ".join(word) + ".")
    hidden = sum(1 for ch, rev in zip(phrase, positions_revealed)
                 if ch != " " and not rev)
    letter_word = "letter" if hidden == 1 else "letters"
    parts.append(f"{hidden} {letter_word} still hidden.")
    return " ".join(parts)


def speak_text_windows(text):
    """Speak text with the built-in Windows voice, if on Windows.

    Uses System.Speech (part of Windows/.NET) through PowerShell:
    no API key, no network, no new library to install. Runs in a
    background thread so the game window never blocks or waits.
    Returns True if speech was started, False otherwise (not on
    Windows, empty text, or PowerShell/SAPI unavailable). The
    caller should then fall back to letting NVDA read the text.

    Honest voice note: this is the Windows system voice (the
    PC's default voice, for example Microsoft David or Zira).
    It is the fallback for "Hear the board": the button tries
    Pat Sajak's Fish Audio voice first (speak_text_pat),
    and only uses this Windows voice when Pat is not
    available -- no key file, no internet, Fish Audio does
    not answer, or the Pat audio will not play. So the board
    is presented as Pat's lines, in the dialog, and spoken
    aloud by Pat when possible, by the Windows voice when
    not (or read by NVDA if that is unavailable too).
    """
    if sys.platform != "win32" or not text:
        return False
    # The speech text built by describe_board() has no apostrophes,
    # so embedding it in a single-quoted PowerShell string is safe.
    safe = text.replace("'", "''")
    ps_command = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.Speak('{safe}');"
    )

    def _run():
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_command],
                timeout=60,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            pass

    try:
        threading.Thread(target=_run, daemon=True).start()
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Pat Sajak's Fish Audio voice for "Hear the board".
#
# Pat's voice in this game is the Fish Audio voice titled
# "patric say jack". Its reference id is stored in
# Sounds/"Pat Sajak Reference Id.txt" (one id, on one line,
# the same pattern as Sounds/"Charlie Sheen Refference Id.txt").
# The id is not a secret, but the Fish Audio API key IS:
# the key is NEVER written into this file, NEVER logged, and
# NEVER pushed to GitHub. At run time it is read only from
# a local file called fish_audio_key.txt in the game folder
# (the same folder as this file), or from the
# FISH_AUDIO_API_KEY environment variable. The file is in
# .gitignore so it can never be pushed by accident.
# One-time setup on the PC: create fish_audio_key.txt in the
# spelling_test_program folder and put the Fish Audio API
# key on one line in it. Do NOT push that file.
# If the key file is missing or empty, or there is no
# internet, or Fish Audio does not answer, or the spoken
# board will not play, "Hear the board" falls back to the
# Windows voice above (speak_text_windows), and says so in
# the feedback area in plain words -- never with the key.
# ---------------------------------------------------------------------------

PAT_REFERENCE_ID_FALLBACK = "b5d8000d37ef4e6aa64306f4152379b5"
PAT_REFERENCE_ID_FILE = "Pat Sajak Reference Id.txt"
FISH_AUDIO_KEY_FILE = "fish_audio_key.txt"
FISH_AUDIO_TTS_URL = "https://api.fish.audio/v1/tts"
FISH_AUDIO_TTS_MODEL = "s2.1-pro-free"  # free model, not paid s2.1-pro


def _game_folder():
    return os.path.dirname(os.path.abspath(__file__))


def _load_pat_reference_id():
    """Pat's Fish Audio reference id, from Sounds/ if present.

    Reads Sounds/"Pat Sajak Reference Id.txt" (one id, one
    line). If that file is missing or empty, uses the id
    this game was built with, so the button still works.
    """
    try:
        path = os.path.join(_game_folder(), "Sounds",
                            PAT_REFERENCE_ID_FILE)
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
        if value:
            return value
    except Exception:
        pass
    return PAT_REFERENCE_ID_FALLBACK


def _load_fish_audio_key():
    """The Fish Audio API key, from the environment or a file.

    The environment variable FISH_AUDIO_API_KEY wins; otherwise
    fish_audio_key.txt in the game folder is read. The value
    is stripped of whitespace. Returns "" when there is no
    key. The key is NEVER printed, logged, or written anywhere.
    """
    value = os.environ.get("FISH_AUDIO_API_KEY", "")
    if value and value.strip():
        return value.strip()
    try:
        path = os.path.join(_game_folder(), FISH_AUDIO_KEY_FILE)
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
        if value:
            return value
    except Exception:
        pass
    return ""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects, like the Fish Audio helper does."""

    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def _fish_audio_tts_bytes(text, api_key, reference_id, _opener=None):
    """Ask Fish Audio to speak text, return the MP3 bytes.

    Same call shape as the Fish Audio helper
    (custom.fish-audio/bin/fish_audio.py tts): POST
    /v1/tts with {"text", "format": "mp3", "chunk_length":
    200, "normalize": true, "reference_id", "language":
    "en"}, Bearer key, model header s2.1-pro-free.
    _opener is a test hook only: a fake opener the tests
    pass in so no real request is ever made in tests.
    Raises RuntimeError with a plain-word reason (never
    containing the key) when Fish Audio does not answer.
    """
    body = {
        "text": text,
        "format": "mp3",
        "chunk_length": 200,
        "normalize": True,
        "reference_id": reference_id,
        "language": "en",
    }
    request = urllib.request.Request(
        FISH_AUDIO_TTS_URL,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key,
            "model": FISH_AUDIO_TTS_MODEL,
        },
    )
    opener = _opener or urllib.request.build_opener(_NoRedirect())
    try:
        with opener.open(request, timeout=60) as response:
            status = response.status
            headers = response.headers
            audio = response.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            "Fish Audio did not answer (status %s) - using the "
            "Windows voice for now" % exc.code)
    except urllib.error.URLError:
        raise RuntimeError(
            "There is no internet connection to Fish Audio right "
            "now - using the Windows voice for now")
    except Exception:
        raise RuntimeError(
            "Fish Audio did not answer - using the Windows voice "
            "for now")
    content_type = ""
    try:
        content_type = headers.get_content_type() if headers else ""
    except Exception:
        pass
    if status != 200 or "json" in content_type:
        raise RuntimeError(
            "Fish Audio did not answer (status %s) - using the "
            "Windows voice for now" % status)
    return audio


def _play_pat_mp3_bytes(audio_bytes):
    """Play Fish Audio MP3 bytes, then delete the temp file.

    The bytes are written to a temp .mp3 file, played
    through pygame, and the file is deleted after playback
    finishes. MP3 through mixer.Sound is only supported on
    some pygame builds, so if Sound will not play it, the
    music stream is tried -- but only when it is not busy,
    so it never cuts off Solve Music or the theme. Returns
    True if it played, False otherwise.
    """
    if not SOUND_AVAILABLE or not audio_bytes:
        return False
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
                suffix=".mp3", prefix="pat_board_",
                delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        try:
            sound = pygame.mixer.Sound(tmp_path)
        except Exception:
            sound = None
        if sound is not None:
            channel = sound.play()
            if channel is None:
                return False
            while channel.get_busy():
                time.sleep(0.1)
            return True
        try:
            if pygame.mixer.music.get_busy():
                return False
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play(loops=0)
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            return True
        except Exception:
            return False
    except Exception:
        return False
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass


def speak_text_pat(text, on_failed=None, _opener=None, _play=None):
    """Speak text in Pat Sajak's Fish Audio voice, if possible.

    Runs in a background thread so the game window never
    freezes. Returns (True, None) when a Pat attempt has
    started, or (False, reason) when Pat is not available
    right now -- for example the key file is missing -- and
    the caller should fall back to the Windows voice.
    The reason is plain words and never contains the key.
    If the attempt starts but Fish Audio or playback then
    fails, on_failed(reason) is called from the background
    thread, so the caller can fall back to the Windows voice
    (use wx.CallAfter to run that fallback on the main
    thread). _opener / _play are test hooks only.
    """
    if not text:
        return (False, "There is no board to read.")
    api_key = _load_fish_audio_key()
    if not api_key:
        return (False, "Pat's voice needs the Fish Audio key "
                       "file - using the Windows voice for now")
    if not SOUND_AVAILABLE:
        return (False, "Pat's voice needs sound on this PC - "
                       "using the Windows voice for now")
    reference_id = _load_pat_reference_id()
    play = _play or _play_pat_mp3_bytes

    def _run():
        try:
            audio = _fish_audio_tts_bytes(
                text, api_key, reference_id, _opener=_opener)
        except Exception as exc:
            if on_failed:
                on_failed(str(exc))
            return
        try:
            played = play(audio)
        except Exception:
            played = False
        if not played and on_failed:
            on_failed("Pat's voice file could not play on this "
                      "PC - using the Windows voice for now")

    try:
        threading.Thread(target=_run, daemon=True).start()
        return (True, None)
    except Exception:
        return (False, "Pat's voice could not start - using the "
                       "Windows voice for now")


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
# Next Scene Groove was removed at Ashley's request
# 2026-11-30: it does not play anywhere in the game now.
BUY_VOWEL_BELL_FILE = "Buy Vowel Bell.mp3"
BUY_VOWEL_CHA_CHING_FILE = "Buy Vowel Cha Ching.mp3"
CLAPPING_FILE = "Clapping.mp3"
CHANT_FILE = "chant.mp3"
SOLVE_MUSIC_FILE = "Solve Music.mp3"
# Puzzle sound: plays once when Start Game puts the puzzle
# board up, as the cue that the puzzle is in play. Not for
# solving (Solve Music) and not for next scene (Next Scene
# Groove).
PUZZLE_FILE = "Puzzle.mp3"
# Spin sound: wheel.mp3 (6.49 sec) matches the ~6.5 second
# spin, so it is the spin sound in on_spin.
SPIN_WHEEL_FILE = "wheel.mp3"
# Every other file sound in Sounds/, wired in below.
# Next Scene Groove: removed at Ashley's request, not
# played anywhere. The file stays in Sounds/.
BANKRUPT_FILE = "Bankrupt.mp3"
BELL_FILE = "Bell for right answer.mp3"
WRONG_FILE = "Wrong Answer.mp3"
END_CREDITS_FILE = "End Credits.mp3"
# Sounds/Wheel2.mp3 is in Sounds/ but is NOT wired to
# anything here. It looks like an alternate wheel sound;
# no use for it is guessed, so it stays unused.
_THEME_PLAYED = False
_THEME_ERROR = ""


def _wav_sibling(filename):
    """WAV copy of an MP3 file sound, if one sits next to it.

    For example "Clapping.mp3" -> "Clapping.wav" in Sounds/.
    pygame.mixer.Sound supports WAV reliably on Windows; MP3
    through mixer.Sound is only supported on some pygame
    builds, while MP3 through mixer.music works. So file
    sounds are shipped as WAV as well as MP3, and the WAV
    is tried first. Returns the WAV path, or None.
    """
    if not filename.lower().endswith(".mp3"):
        return None
    wav_name = filename[:-4] + ".wav"
    wav_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Sounds", wav_name)
    return wav_path if os.path.isfile(wav_path) else None


def play_startup_theme():
    """Play the 30-second theme song once, when the window opens.

    Non-blocking, and it never stops the game starting: if pygame
    is missing, the mixer failed, or the file is missing, it just
    returns False (and records the reason in _THEME_ERROR) and
    the game opens with no theme. It plays on pygame.mixer.music
    (its own stream), so it does not clash with the generated
    sound effects, which use mixer.Sound. It plays once per run,
    does not loop, does not move focus, and does not
    auto-advance anything. Returns True if it started.
    """
    global _THEME_PLAYED, _THEME_ERROR
    if _THEME_PLAYED:
        return True
    _THEME_PLAYED = True
    if not SOUND_AVAILABLE:
        _THEME_ERROR = "pygame is not available, so no theme played."
        print("Theme song: " + _THEME_ERROR, file=sys.stderr)
        return False
    try:
        theme_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "Sounds", THEME_SONG_FILE)
        if not os.path.isfile(theme_path):
            _THEME_ERROR = "Theme file missing: Sounds/" + THEME_SONG_FILE
            print("Theme song: " + _THEME_ERROR, file=sys.stderr)
            return False
        pygame.mixer.music.load(theme_path)
        # Theme at half volume, not full blast: the announcer
        # has to speak over this music and be heard clearly.
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(loops=0)
        return True
    except Exception as exc:
        _THEME_ERROR = f"Theme song failed to play: {exc}"
        print("Theme song: " + _THEME_ERROR, file=sys.stderr)
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        return False


# ---------------------------------------------------------------------------
# Intro sequencer and file sounds (chant, announcer, host, next scene,
# clapping, buy-a-vowel bell + cha-ching, solve music). These are
# methods on WheelFrame below, because the pygame.mixer.Sound
# objects must be kept alive in self._file_sounds while they play,
# and the intro timing uses a wx.Timer so nothing blocks the
# window. Timeline, from window open, as Ashley
# asked 2026-11-30 ~19:32 EST: chant first, alone,
# then theme, then clapping while the theme plays,
# then the announcer while the theme and the
# clapping are both playing, then Pat last:
#   0.0 s  chant (3.41 s) -- chant first, alone
#   4.0 s  theme song starts, 30 seconds
#   6.0 s  clapping (7.52 s), while the theme plays
#   8.0 s  announcer (32.18 s), while the theme
#          and the clapping are both playing
#  40.7 s  host Pat Sajak says welcome (65.75 s), alone
# After that the game waits: it never auto-starts, and Start Game
# is still pressed by hand. The Next Scene Groove was removed
# and plays nowhere. Solve Music
# plays when the Solve the Phrase dialog opens. The buy-a-vowel
# bell then cha-ching plays in _on_buy_letter for a vowel.
# If a file sound fails, _play_file_sound writes the reason to
# the feedback area instead of skipping silently.
# Delays in INTRO_STEPS are the wait after the previous step.
# ---------------------------------------------------------------------------

# Intro in Wheel of Fortune order, as Ashley
# asked 2026-11-30 ~19:32 EST: chant first, then
# theme, then clapping, then the announcer while
# the theme song is playing and the clapping is
# playing too, then Pat. This undoes the earlier
# one-at-a-time version: clapping and the announcer
# now overlap the theme on purpose. The theme is on
# pygame.mixer.music and the other sounds are on
# mixer.Sound channels, so they can play together.
INTRO_STEPS = [
    (0, CHANT_FILE),           # chant first, alone, 3.41 s
    (4000, THEME_SONG_FILE),   # theme next, 30.0 s
    (2000, CLAPPING_FILE),     # clapping, 2 s into the theme
    (2000, ANNOUNCER_FILE),    # announcer, while theme and clapping play
    (32700, HOST_FILE),        # Pat last, after the announcer, 65.75 s
]
# The first number in INTRO_STEPS is the wait after
# the previous step, in ms.


# ---------------------------------------------------------------------------
# Game logic. No wx, no sound: pure state, driven by the GUI frame.
# ---------------------------------------------------------------------------

TOSSUP_PRIZE = 1000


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
        # Toss-up: a short puzzle before the main game, like
        # Wheel of Fortune. Letters are revealed one at a time,
        # a player buzzes in and types the whole phrase. A
        # correct toss-up wins $1,000 and that player starts
        # the main game. A wrong toss-up locks that player out
        # of this toss-up only.
        self.tossup_active = False
        self.tossup_category = ""
        self.tossup_phrase = ""
        self.tossup_revealed = []
        self.tossup_out = set()
        self.tossup_winner = None
        self.tossup_buzzer = None

    def in_game(self):
        return bool(self.players)

    def start_game(self, names):
        # Start Game now starts a toss-up first, then the
        # main phrase. See start_tossup / start_main_phrase.
        self.players = [{"name": n, "bank": 0} for n in names]
        self.current = 0
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.category = ""
        self.phrase = ""
        self.positions_revealed = []
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0
        self.solves_attempted = 0
        self.start_tossup()

    def start_tossup(self):
        """Pick a toss-up phrase and start the toss-up."""
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        self.tossup_category = category
        self.tossup_phrase = phrase
        self.tossup_revealed = [ch == " " for ch in phrase]
        self.tossup_out = set()
        self.tossup_winner = None
        self.tossup_buzzer = None
        self.tossup_active = True

    def tossup_board(self):
        """Toss-up phrase with hidden letters as underscores."""
        words = []
        current = []
        for ch, rev in zip(self.tossup_phrase,
                           self.tossup_revealed):
            if ch == " ":
                if current:
                    words.append(" ".join(current))
                    current = []
            else:
                current.append(ch if rev else "_")
        if current:
            words.append(" ".join(current))
        return "   ".join(words)

    def tossup_hidden_count(self):
        return sum(1 for ch, rev in zip(self.tossup_phrase,
                                        self.tossup_revealed)
                   if ch != " " and not rev)

    def reveal_next_tossup_letter(self):
        """Reveal the next hidden toss-up letter, left to right.

        Returns the letter, or None if every letter is shown.
        """
        if not self.tossup_active:
            return None
        for i, ch in enumerate(self.tossup_phrase):
            if ch != " " and not self.tossup_revealed[i]:
                self.tossup_revealed[i] = True
                return ch
        return None

    def solve_tossup(self, text, player_index):
        """Try a toss-up solve. Returns True on a win.

        A correct solve wins $1,000 for that player, ends
        the toss-up, and that player starts the main game.
        A wrong solve locks that player out of this toss-up;
        if every player is locked out, the toss-up ends
        with no winner.
        """
        self.solves_attempted += 1
        if normalize_phrase(text) == self.tossup_phrase:
            self.tossup_winner = player_index
            self.players[player_index]["bank"] += TOSSUP_PRIZE
            self.tossup_active = False
            return True
        self.tossup_out.add(player_index)
        if len(self.tossup_out) >= len(self.players):
            self.tossup_active = False
            self.tossup_winner = None
        return False

    def start_main_phrase(self):
        """Pick the main phrase, after the toss-up ends."""
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        self.current = (self.tossup_winner
                        if self.tossup_winner is not None else 0)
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
    """Ask for the full phrase, showing the board Pat is presenting.

    The dialog shows the category and the board exactly as it
    stands: revealed letters, underscores for hidden letters.
    It never shows the hidden answer. The "Hear the board"
    button speaks that board (category, each word as revealed
    letters and "blank", how many letters are still hidden).
    It tries Pat Sajak's Fish Audio voice first
    (speak_text_pat, key from fish_audio_key.txt), and falls
    back to the built-in Windows voice, or NVDA reading the
    board text if Windows speech is unavailable too. If Pat
    is not available, the reason is written in the feedback
    area in plain words.
    """

    def __init__(self, parent, category="", board_display="",
                 board_speech=""):
        super().__init__(parent, title="Solve the Phrase",
                         style=wx.DEFAULT_DIALOG_STYLE)
        self.SetName("Solve the phrase dialog")
        self.board_speech = board_speech
        sizer = wx.BoxSizer(wx.VERTICAL)
        label = wx.StaticText(self, label="Type the whole phrase. "
                                          "Use spaces between words.")
        label.SetName("Solve instructions")
        sizer.Add(label, 0, wx.ALL, 10)
        # Pat presents the board: category + board, as text NVDA
        # can read. The board is a read-only text box (focusable,
        # so NVDA reads it when you Tab to it), not a static
        # label that Tab skips over.
        category_label = wx.StaticText(
            self, label="Category: " + (category or "(no game)"))
        category_label.SetName("Category")
        sizer.Add(category_label, 0, wx.ALL, 10)
        board_label = wx.StaticText(self, label="Phrase board:")
        board_label.SetName("Phrase board label")
        sizer.Add(board_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        self.board_ctrl = wx.TextCtrl(
            self, value=board_display, size=(380, 60),
            style=wx.TE_MULTILINE | wx.TE_READONLY)
        self.board_ctrl.SetName("Phrase board")
        sizer.Add(self.board_ctrl, 0, wx.ALL | wx.EXPAND, 10)
        self.hear_button = wx.Button(self, label="&Hear the board")
        self.hear_button.SetName("Hear the board")
        self.hear_button.SetToolTip(
            "Hear the category and the phrase board: revealed "
            "letters and blanks for hidden letters.")
        self.hear_button.Bind(wx.EVT_BUTTON, self.on_hear_board)
        sizer.Add(self.hear_button, 0, wx.ALL, 10)
        self.field = wx.TextCtrl(self, size=(380, -1), style=wx.TE_PROCESS_ENTER)
        self.field.SetName("Your solution")
        sizer.Add(self.field, 0, wx.ALL, 10)
        buttons = self.CreateButtonSizer(wx.OK | wx.CANCEL)
        sizer.Add(buttons, 0, wx.ALL, 10)
        self.SetSizer(sizer)
        self.Fit()
        self.field.Bind(wx.EVT_TEXT_ENTER, self.on_enter)
        self.Bind(wx.EVT_BUTTON, self.on_ok, id=wx.ID_OK)

    def on_hear_board(self, event):
        """Speak the board in Pat's voice, or fall back.

        Tries Pat Sajak's Fish Audio voice first. If Pat is
        not available right now, or the Pat attempt fails,
        falls back to the Windows voice, and if that fails
        too, puts focus on the board text so NVDA reads it.
        The fallback runs on the main thread (wx.CallAfter)
        because the Pat failure is reported from a background
        thread. The reason Pat was not used is written in
        the feedback area, in plain words, never with the key.
        """
        if not self.board_speech:
            self.board_ctrl.SetFocus()
            return
        started, reason = speak_text_pat(
            self.board_speech,
            on_failed=lambda r: wx.CallAfter(
                self._hear_board_fallback, r))
        if started:
            return
        self._hear_board_fallback(reason)

    def _hear_board_fallback(self, reason):
        """Windows voice (then NVDA) after Pat was not used."""
        if reason:
            parent = None
            get_parent = getattr(self, "GetParent", None)
            if callable(get_parent):
                try:
                    parent = get_parent()
                except Exception:
                    parent = None
            if parent is not None and hasattr(parent,
                                             "append_feedback"):
                try:
                    parent.append_feedback(
                        "Hear the board: " + reason + ".")
                except Exception:
                    pass
        if self.board_speech and speak_text_windows(self.board_speech):
            return
        # No Windows speech: put focus on the board text so
        # NVDA reads it out loud instead.
        self.board_ctrl.SetFocus()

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
- When the window opens: the chant first, then the theme song,
  then clapping while the theme song is playing, then the
  announcer while the theme song and the clapping are playing,
  then host Pat Sajak says welcome. The game waits
  for you to press Start Game.
- The 15-second next-scene groove plays when the game starts.
  It is for the next scene only, never for solving.
- Solving plays Solve Music when the Solve the Phrase dialog
  opens. The dialog shows the category and the board, and
  the "Hear the board" button speaks the board (revealed
  letters and blanks) in Pat Sajak's Fish Audio voice when
  his key file is there, or with the Windows system voice
  if Pat is not available, or NVDA reads the board if
  Windows speech is not available. It never says the hidden
  letters.
- Buying a vowel ($100) plays a soft bell, then a cash-register
  cha-ching.
- If a sound file is missing or fails to play, the reason is
  written in the feedback area instead of failing silently.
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
        # True while the wheel.mp3 spin sound is playing; the
        # generated ticks are then skipped (see on_spin).
        self._spin_file_playing = False
        self.spin_result = None       # (kind, value) from the last spin
        self.spin_bank_before = 0
        self.spin_tick = 0
        self.spin_total_ticks = 22
        self.spin_base_interval = 90
        self.spin_accel = 18
        self.spin_timer = wx.Timer(self)
        self.spin_timer.Bind(wx.EVT_TIMER, self.on_spin_tick)

        # Intro sequencer (chant + theme + clapping + announcer + host).
        # File sounds are kept in _file_sounds so pygame does not
        # drop them while they play; delayed calls are kept in
        # _delayed_calls for the same reason.
        self._file_sounds = {}
        self._file_channels = {}
        self._delayed_calls = []
        # Sound problems are recorded here and written to the
        # feedback area, so a missing/failed sound is never
        # swallowed silently (see _play_file_sound).
        self._sound_errors = []
        self.last_sound_error = ""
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
                  "of players and press Start Game. First comes a "
                  "toss-up for $1,000: letters appear one at a time, "
                  "buzz in when you know it. Then the main game: a "
                  "category and a phrase are picked, and players take "
                  "turns spinning, buying letters, and solving. Pat "
                  "reads the board out loud automatically whenever "
                  "it changes, so you do not have to ask him.",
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

        # --- Toss-up buttons (used first, before the main game) ---
        self.tossup_reveal_button = wx.Button(
            panel, label="&Reveal Next Toss-Up Letter")
        self.tossup_reveal_button.SetName("Reveal Next Toss-Up Letter")
        self.tossup_reveal_button.SetToolTip(
            "Reveal the next letter of the toss-up puzzle.")
        self.tossup_reveal_button.Bind(
            wx.EVT_BUTTON, self.on_reveal_tossup)
        sizer.Add(self.tossup_reveal_button, 0, wx.ALL, 8)

        self.tossup_buzz_button = wx.Button(
            panel, label="Toss-Up &Buzz In to Solve ($1,000)")
        self.tossup_buzz_button.SetName("Toss-Up Buzz In to Solve")
        self.tossup_buzz_button.SetToolTip(
            "Buzz in when you know the toss-up phrase, then "
            "type the whole phrase. A correct toss-up wins "
            "$1,000.")
        self.tossup_buzz_button.Bind(wx.EVT_BUTTON, self.on_buzz_tossup)
        sizer.Add(self.tossup_buzz_button, 0, wx.ALL, 8)

        # --- Hear the board, in Pat's voice ---
        self.hear_board_button = wx.Button(
            panel, label="&Hear the Board (Pat)")
        self.hear_board_button.SetName("Hear the Board")
        self.hear_board_button.SetToolTip(
            "Pat reads the board out loud: the category, the "
            "revealed letters, and blanks for hidden letters.")
        self.hear_board_button.Bind(wx.EVT_BUTTON, self.on_hear_board)
        sizer.Add(self.hear_board_button, 0, wx.ALL, 8)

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

    # ---------- file sounds (chant, announcer, host, next scene,
    # clapping, solve music, puzzle, wheel, buy-a-vowel) ----------

    def _report_sound_error(self, message):
        """Record a sound failure and make it visible, not silent.

        The reason goes to stderr, to self._sound_errors /
        self.last_sound_error, and to the feedback area, so a
        blind player can find it in the feedback text instead
        of just hearing nothing. The game keeps working.
        """
        self.last_sound_error = message
        self._sound_errors.append(message)
        print("Sound problem: " + message, file=sys.stderr)
        try:
            self.append_feedback("Sound problem: " + message)
        except Exception:
            pass

    def _play_file_sound(self, filename):
        """Play one file from Sounds/ on a mixer.Sound channel.

        Voice/music files play on Sound channels, so they can
        overlap the theme, which is on pygame.mixer.music.
        Tries, in order:
          1. the WAV copy next to the MP3 (for example
             Clapping.wav), because mixer.Sound supports WAV
             reliably on Windows while MP3 through mixer.Sound
             is only supported on some pygame builds;
          2. the MP3 itself through mixer.Sound;
          3. the MP3 through mixer.music, but ONLY if the
             music stream is not busy -- using music while the
             theme is playing would cut the theme off, so an
             intro step that fails while the theme plays is
             reported instead of cutting the theme.
        Returns True if it started, False otherwise. A failure
        is reported in the feedback area (see
        _report_sound_error), never swallowed silently.
        """
        if not SOUND_AVAILABLE:
            self._report_sound_error(
                f"{filename} did not play: pygame is not available.")
            return False
        base = os.path.dirname(os.path.abspath(__file__))
        wav_path = _wav_sibling(filename)
        tried = []
        last_error = None
        for path in [p for p in (wav_path,
                                 os.path.join(base, "Sounds", filename))
                     if p]:
            tried.append(os.path.basename(path))
            try:
                if not os.path.isfile(path):
                    continue
                sound = pygame.mixer.Sound(path)
                self._file_sounds[filename] = sound
                channel = sound.play()
                if channel is None:
                    raise RuntimeError("no free mixer channel")
                self._file_channels[filename] = channel
                return True
            except Exception as exc:
                # Keep the real reason: do not overwrite it
                # after the loop (a for...else here would do
                # exactly that, and report "file missing" for
                # a channel/format failure instead).
                last_error = exc
        # Last resort, standalone sounds only: the music stream.
        # Never while the theme (or another music sound) is busy.
        try:
            if not pygame.mixer.music.get_busy():
                path = os.path.join(base, "Sounds", filename)
                if os.path.isfile(path):
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.play(loops=0)
                    return True
        except Exception as exc:
            last_error = exc
        reason = f"{last_error}" if last_error else "file missing"
        self._report_sound_error(
            f"{filename} did not play ({', '.join(tried)} tried): "
            f"{reason}. The game still works, but that sound "
            "did not play.")
        return False

    def _stop_file_sound(self, filename):
        """Stop one file sound if it is still playing."""

        try:
            channel = self._file_channels.get(filename)
            if channel is not None and channel.get_busy():
                channel.stop()
        except Exception:
            pass

    def start_intro_sequence(self):
        """Start the intro: chant, theme, clapping, announcer, Pat.

        Chant first, alone, then theme, then clapping
        while the theme plays, then the announcer while
        the theme and the clapping play, then Pat last.
        Non-blocking: a one-shot wx.Timer steps through
        INTRO_STEPS. Call once, from main(). Does nothing
        if pygame is missing or if it has already started.
        Never auto-starts the game. The theme is played
        by the intro itself, as step 2, so main() must
        NOT play it separately.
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
        if filename == ANNOUNCER_FILE:
            # Announcer must speak over the music well: duck
            # the theme down to a quarter volume while he
            # talks, so his voice is on top, not buried.
            try:
                pygame.mixer.music.set_volume(0.25)
            except Exception:
                pass
        if filename == HOST_FILE:
            # Pat comes after the announcer: bring the music
            # back up a little (the theme is nearly done
            # by now, so this is harmless if it already ended).
            try:
                pygame.mixer.music.set_volume(0.5)
            except Exception:
                pass
        if filename == THEME_SONG_FILE:
            # Theme plays on the music stream, not a Sound
            # channel, so it is played here, not by
            # _play_file_sound. If it fails, the reason is
            # in the feedback area, and the intro moves on.
            if not play_startup_theme():
                self.append_feedback("Theme song: " + _THEME_ERROR)
        else:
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

    def _set_tossup_enabled(self, enabled):
        for b in (self.tossup_reveal_button, self.tossup_buzz_button):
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
            self._set_tossup_enabled(False)
            self.hear_board_button.Disable()
            self.new_game_button.Disable()
            self.save_button.Disable()
            return

        # Toss-up first: show the toss-up board, not the main
        # board, and only the toss-up buttons (plus Hear the
        # Board, in Pat's voice) are live.
        if g.tossup_active:
            self.category_label.SetLabel(
                "Toss-Up! Category: " + g.tossup_category)
            self.phrase_label.SetLabel(g.tossup_board())
            self.turn_label.SetLabel(
                "Toss-Up! $1,000. Reveal a letter, then buzz "
                "in when you know it.")
            hidden = g.tossup_hidden_count()
            self.letters_label.SetLabel(
                f"Toss-up letters still hidden: {hidden}")
            self.banks_label.SetLabel(
                "Banks: " + "   ".join(
                    f"{p['name']}: ${p['bank']}" for p in g.players))
            self._set_actions_enabled(False)
            self._set_tossup_enabled(True)
            self.hear_board_button.Enable()
            self.new_game_button.Disable()
            self.save_button.Enable()
            return

        self.hear_board_button.Enable()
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
        self._set_tossup_enabled(False)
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

    def _ask_phrase(self, tossup=False):
        # Pat presents the board in the dialog: category and the
        # board as it stands (revealed letters, underscores for
        # hidden letters). The hidden answer is never passed in.
        # For a toss-up, Pat presents the toss-up board instead.
        if tossup:
            category = self.game.tossup_category
            board_display = self.game.tossup_board()
            board_speech = describe_board(
                category, self.game.tossup_phrase,
                self.game.tossup_revealed)
        else:
            category = self.game.category
            board_display = self.phrase_display()
            board_speech = describe_board(
                category, self.game.phrase,
                self.game.positions_revealed)
        dlg = SolveDialog(
            self,
            category=category,
            board_display=board_display,
            board_speech=board_speech)
        text = dlg.open()
        dlg.Destroy()
        return text

    def _current_board_speech(self):
        """Speech text for the board Pat reads out loud."""
        if self.game.tossup_active:
            return describe_board(
                self.game.tossup_category, self.game.tossup_phrase,
                self.game.tossup_revealed)
        if not self.game.in_game() or not self.game.phrase:
            return ""
        return describe_board(
            self.game.category, self.game.phrase,
            self.game.positions_revealed)

    def on_hear_board(self, event):
        """Pat reads the board out loud, on the main window.

        Tries Pat Sajak's Fish Audio voice first, then the
        Windows voice, then NVDA reading the board text.
        Works for the toss-up board and for the main board.
        """
        speech = self._current_board_speech()
        if not speech:
            self.append_feedback(
                "There is no board to read yet. "
                "Press Start Game first.")
            return
        started, reason = speak_text_pat(
            speech,
            on_failed=lambda r: wx.CallAfter(
                self._hear_board_fallback_main, r))
        if started:
            self.append_feedback("Pat is reading the board.")
            return
        self._hear_board_fallback_main(reason)

    def _hear_board_fallback_main(self, reason):
        if reason:
            self.append_feedback(
                "Pat could not read the board: " + reason +
                " Using the Windows voice instead.")
        if not speak_text_windows(self._current_board_speech()):
            self.phrase_label.SetFocus()

    def _auto_read_board(self):
        """Pat automatically reads the board, no button needed.

        Called whenever the board changes: when the toss-up
        starts, when a toss-up letter is revealed, when the
        main game starts, after a spin, after buying a
        letter, and after passing the turn. Tries Pat's
        Fish Audio voice first, then the Windows voice.
        The Hear the Board button is still there if she
        wants Pat to read it again.
        """
        speech = self._current_board_speech()
        if not speech:
            return
        started, reason = speak_text_pat(
            speech,
            on_failed=lambda r: wx.CallAfter(
                self._hear_board_fallback_main, r))
        if not started:
            self._hear_board_fallback_main(reason)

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
        # Start Game starts a toss-up first ($1,000), then
        # the main game. The main phrase is picked only
        # after the toss-up ends.
        self.game.start_game(names)
        self._set_setup_enabled(False)
        plural = "s" if count > 1 else ""
        self.set_feedback(
            f"Toss-Up! {count} player{plural}, $1,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def _start_main_after_tossup(self):
        """Pick the main phrase and start the main game."""
        self.game.start_main_phrase()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Main game! Category: {self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()

    def on_reveal_tossup(self, event):
        if not self.game.tossup_active:
            return
        letter = self.game.reveal_next_tossup_letter()
        if letter is None:
            self.append_feedback(
                "Every toss-up letter is shown now. "
                "Buzz in when you know it.")
            self.tossup_buzz_button.SetFocus()
        else:
            self.sound.play("ding")
            self.append_feedback(
                f"Toss-up letter revealed: {letter}. "
                f"Board: {self.game.tossup_board()}")
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def on_buzz_tossup(self, event):
        g = self.game
        if not g.tossup_active:
            return
        # Who buzzed? One player: that player. More than
        # one: pick the player from a native list, so NVDA
        # can read it.
        if len(g.players) == 1:
            buzzer = 0
        else:
            names = [p["name"] for p in g.players]
            dlg = wx.SingleChoiceDialog(
                self, "Who buzzed in?", "Toss-Up Buzz In",
                names)
            dlg.SetName("Who buzzed in")
            if dlg.ShowModal() != wx.ID_OK:
                dlg.Destroy()
                return
            buzzer = dlg.GetSelection()
            dlg.Destroy()
        if buzzer in g.tossup_out:
            self.append_feedback(
                f"{g.players[buzzer]['name']} already tried this "
                "toss-up and is out. Another player can buzz in.")
            return
        self._play_file_sound(SOLVE_MUSIC_FILE)
        text = self._ask_phrase(tossup=True)
        if text is None:
            return  # cancelled
        if g.solve_tossup(text, buzzer):
            winner = g.players[buzzer]
            self.sound.play("win")
            self.append_feedback(
                f"Toss-Up solved! {winner['name']} wins $1,000 "
                f"and now has ${winner['bank']}. "
                f"The toss-up was: {g.tossup_phrase}")
            self._start_main_after_tossup()
        else:
            if g.tossup_active:
                self.append_feedback(
                    f"Sorry, that is not the toss-up. "
                    f"{g.players[buzzer]['name']} is out of this "
                    "toss-up. Reveal another letter or buzz in.")
                self.update_all()
                self.tossup_reveal_button.SetFocus()
            else:
                self.append_feedback(
                    "No one solved the toss-up. "
                    f"It was: {g.tossup_phrase}. "
                    "Starting the main game.")
                self._start_main_after_tossup()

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
        # The Next Scene Groove was removed, so there is
        # nothing to stop here. A spin plays only wheel.mp3.
        # Spin the wheel sound: wheel.mp3 is 6.49 seconds, the
        # same length as the ~6.5 second spin, so it is the spin
        # sound. If it starts, the generated ticks are not
        # needed on top of it; if it fails to play, the ticks
        # are the fallback so the spin is still audible.
        self._spin_file_playing = self._play_file_sound(SPIN_WHEEL_FILE)
        self.spinning = True
        self.append_feedback("Spinning the wheel...")
        self.update_all()
        self.spin_timer.Start(self.spin_base_interval)

    def on_spin_tick(self, event):
        self.spin_tick += 1
        if SOUND_AVAILABLE and not self._spin_file_playing:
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
        self._spin_file_playing = False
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
            if not self._play_file_sound(BANKRUPT_FILE):
                self.sound.play("bankrupt")
            self.append_feedback(
                f"{value}! {player['name']}'s bank is now $0. "
                "The turn must pass.\n"
                "Press Give Up to pass to the next player."
            )
            self.pass_button.SetFocus()
        self.update_all()
        self._auto_read_board()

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
            if not self._play_file_sound(BELL_FILE):
                self.sound.play("ding")
            plural = "s" if count > 1 else ""
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                f"{player['name']} now has ${player['bank']}."
            )
        else:
            if not self._play_file_sound(WRONG_FILE):
                self.sound.play("boop")
            self.append_feedback(
                f"{letter}: sorry, there is no {letter} in the phrase. "
                f"You spent ${cost}. {player['name']} now has "
                f"${player['bank']}."
            )
        self.update_all()
        self._auto_read_board()
        focus_button.SetFocus()

    def on_solve(self, event):
        g = self.game
        if g.state() == "over":
            return
        # Solving music: Solve Music plays when the Solve the
        # Phrase dialog opens. The Next Scene Groove was
        # removed and is never played for solving.
        self._play_file_sound(SOLVE_MUSIC_FILE)
        text = self._ask_phrase()
        if text is None:
            return  # cancelled
        if g.attempt_solve(text):
            self.sound.play("win")
            # End of the round: the phrase is solved. The
            # Next Scene Groove was removed at Ashley's
            # request, so End Credits plays now, directly.
            self._play_file_sound(END_CREDITS_FILE)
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
            if not self._play_file_sound(WRONG_FILE):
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
        self._auto_read_board()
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
    # Do NOT play the theme here. The intro plays it as
    # step 2, after the chant, so the chant is heard
    # first and the theme does not drown the announcer.
    frame.start_intro_sequence()
    app.MainLoop()


if __name__ == "__main__":
    main()
