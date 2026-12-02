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
- 1 to 3 players. Start Game begins with Toss-Up 1 for
  $1,000, then Toss-Up 2 for $1,000: letters appear one at
  a time, buzz in when you know it, type the whole phrase.
  A correct toss-up wins $1,000. A wrong toss-up locks that
  player out of that toss-up only. The winner of Toss-Up 2
  starts Round 1 (if nobody solves Toss-Up 2, the Toss-Up 1
  winner starts Round 1, or player 1 if nobody solved
  either toss-up).
- Then Round 1 begins: a category and a phrase are chosen.
  Round 1 is a proper separate round (round_number = 1,
  round_over, round_winner). It starts with the toss-up
  winner. Solving the phrase ends Round 1 cleanly; it does
  NOT end the whole game. Round 2 then begins, as below.
  Pat reads the board out loud automatically whenever it
  changes, so you do not have to ask him. The Hear the Board
  button is still there if you want him to read it again.
- Then Round 2 begins: a fresh category and phrase, started
  by the Round 1 winner. Round 2 is a proper separate round
  (round_number = 2, round_over, round_winner). Its wheel
  is mostly $500 to $900 with a top wedge of $3,500, and it
  adds two Mystery wedges: one hides $10,000, one hides
  Bankrupt. Land on a Mystery wedge and guess a correct
  letter (that guess is free), and you can take $1,000 for
  each time the letter appears, or turn the wedge over to
  reveal what is underneath. Solving the phrase ends Round 2
  cleanly; it does NOT end the whole game. Round 3 then
  begins, then Round 4, then the Bonus Round, in that order.
  Between Round 3 and Round 4 is the Triple Toss-Up: three
  quick toss-ups in a row, each $2,000, same buzz-in /
  reveal / lockout rules. The winner of the third Triple
  Toss-Up starts Round 4 (if nobody solves a Triple
  Toss-Up, play moves to the next one; if nobody solves
  the third, Round 4 starts with the Round 3 winner).
  Round 2 spins play Sounds/Wheel2.mp3 (in Sounds/ on
  GitHub, 155,708 bytes; there is no WAV copy of it, so
  it plays through mixer.Sound as an MP3, with the
  generated ticks as fallback if that fails). Clock1.mp3
  and Clock2.mp3 are also in Sounds/ on GitHub, but they
  are NOT wired into Round 2: Round 2 has no timed part,
  so there is no clear purpose for a clock sound here.
  A clock sound fits a timed round better, such as the
  Bonus Round's 10-second solve, so they are left for
  that, not guessed into Round 2.
- On your turn you may: Spin the Wheel, Solve the Phrase, or
  Give Up (pass the turn).
- A money spin adds dollars to your bank. After a money spin you may
  also: Buy a Consonant ($250), Buy a Vowel ($100), spin again, solve
  or give up. Buying a letter you cannot afford is refused
  in the game logic and never takes the bank below $0.
- Bankrupt or Bankruptcy wipes your bank, and you must pass the turn.
- A wrong guess at the phrase passes your turn; you keep your money.
- Solving the phrase correctly wins Round 1; you keep your bank.
- When every letter is revealed, you can only Solve or Give Up.

Round 1 spin values -- CHANGED in this build, as Ashley
agreed: the show's Round 1 wheel, mostly $500 to $900 with
a top value of $2,500. WHEEL_SPACES below is now the Round 1
wheel: 22 dollar wedges from $500 to $900 plus one $2,500
top wedge, one BANKRUPT and one BANKRUPTCY (Lose a Turn).
The old values were $100 to $950 with no $2,500 wedge.

Round 2 -- BUILT in this build, as Ashley agreed: most
wedges still $500 to $900, top value rises to $3,500 in
Rounds 2 and 3, and Round 2 adds the two Mystery wedges
(one hides $10,000, one hides Bankrupt). Wheel2.mp3 is
the second-round spin sound, verified in Sounds/ on
GitHub at head b7612f6. Clock1.mp3 and Clock2.mp3 are
also in Sounds/ on GitHub, but are NOT wired into
Round 2 (no timed part in Round 2; see above).

Round 3 -- BUILT in this build, as Ashley agreed: most
wedges $500 to $900, top value $3,500 (same top as
Round 2), it is the Prize Puzzle round (the winner
wins a prize), and the Express wedge is added in
Round 3. Land on Express and guess a correct letter,
and you can play Express -- $1,000 per letter without
spinning, but a wrong letter in Express mode is
Bankrupt -- or continue normally. Report back before
starting Round 4.
Round 4 -- BUILT in this build, as Ashley agreed: the
speed-up round, top value $5,000. The host spins, then
players take turns guessing letters for free, each
correct letter worth the host's spin value; a wrong
guess passes the turn. Solving ends Round 4 only, and
the player with the most money goes to the Bonus Round.
Bonus Round -- BUILT in this build, as Ashley agreed:
the winner alone, R, S, T, L, N, E already filled in,
pick 3 more consonants and 1 vowel, then 10 seconds
to solve. Clock1.mp3 plays for the 10-second solve.
Solving wins the $25,000 bonus prize; failing ends
the game cleanly with a total. The Triple Toss-Up
(between Round 3 and Round 4 on the show) IS built:
three $2,000 toss-ups in a row, and the winner of
the third one starts Round 4. Toss-Up 2 IS built:
two $1,000 toss-ups open the game, and the winner
of Toss-Up 2 starts Round 1.

Categories: every puzzle in the game has a category
from CATEGORY_PHRASES (12 categories, 10 phrases each):
Toss-Up 1, Toss-Up 2, each Triple Toss-Up, Rounds 1-4
and the Bonus Round each pick a fresh category and
phrase. Pat announces / reads the category out loud
before the puzzle starts (describe_board starts with
"Category: ..." and _auto_read_board speaks it), and
the category is shown in the game text for NVDA
(the Category label, the feedback text, and the Solve
dialog all show it). No new phrases were invented.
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
# Round 1 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $2,500. Later rounds use their
# own wheels (see wheel_spaces_for_round).
WHEEL_SPACES = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500, 900, 600,
    2500, "BANKRUPT", "BANKRUPTCY",
]

# Round 2 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $3,500, plus two Mystery wedges.
# 24 wedges total: 20 dollar wedges, MYSTERY_10000 (hides
# $10,000), MYSTERY_BANKRUPT (hides Bankrupt), BANKRUPT
# and BANKRUPTCY (Lose a Turn). A Mystery wedge is NOT a
# normal special: landing on one does not wipe the bank
# and does not pass the turn by itself. It waits for the
# next letter guess (see WheelGame.mystery_pending).
WHEEL_SPACES_ROUND2 = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500,
    3500,
    "MYSTERY_10000", "MYSTERY_BANKRUPT", "BANKRUPT", "BANKRUPTCY",
]


def wheel_spaces_for_round(round_number):
    """The wheel for a round: Round 2's, Round 3's or
    Round 4's wheel, else Round 1's."""
    if round_number == 2:
        return WHEEL_SPACES_ROUND2
    if round_number == 3:
        return WHEEL_SPACES_ROUND3
    if round_number == 4:
        return WHEEL_SPACES_ROUND4
    return WHEEL_SPACES

# Round 3 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $3,500 (same top as Round 2),
# plus one Express wedge. 24 wedges total: 21 dollar
# wedges, EXPRESS, BANKRUPT and BANKRUPTCY (Lose a Turn).
# Round 3 is the Prize Puzzle round: the winner wins a
# prize as well as keeping the bank.
WHEEL_SPACES_ROUND3 = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500, 900,
    3500,
    "EXPRESS", "BANKRUPT", "BANKRUPTCY",
]

# Round 4 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $5,000. 24 wedges total: 22
# dollar wedges, BANKRUPT and BANKRUPTCY. Round 4 is
# the speed-up round: the host spins, then players take
# turns guessing letters for free, each correct letter
# worth the host's spin value.
WHEEL_SPACES_ROUND4 = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500, 900, 600,
    5000, "BANKRUPT", "BANKRUPTCY",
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

# ---------------------------------------------------------------------------
# NPC competitors (Ashley approved, hear-first, 2026-12-01).
#
# Ashley is the human player. The three NPCs play alongside
# her: Christina (girl), Clyde McBride (young male) and
# Arnold. Each NPC speaks in its own Fish Audio voice, with
# the voice ids below -- the same key / fallback pattern as
# Pat (speak_text_npc / _fish_audio_tts_bytes, key from
# fish_audio_key.txt or FISH_AUDIO_API_KEY, Windows voice
# fallback, key never logged). The NPCs do not peek at the
# hidden phrase: they guess letters in frequency order and
# only solve when almost every letter is already revealed.
#
# The announcer is NOT an NPC and is NOT changed here.
# The intro announcer is the file Sounds/Announcer
# Opening.mp3, played at 8 seconds into the intro while
# the theme and the clapping play, before Pat's welcome
# (see INTRO_STEPS and ANNOUNCER_FILE, untouched). Its
# Fish Audio voice is Charlie Sheen, reference id
# ANNOUNCER_REFERENCE_ID below, used only to record
# which voice that file was made with -- the intro still
# plays the file, it does not call Fish Audio for it.
# ---------------------------------------------------------------------------
ANNOUNCER_REFERENCE_ID = "d7ebcc271a2242bdb63a18a6bd6aa83f"
NPC_VOICES = {
    "Christina": "03f3d46500014d31b9c87eea2bbe460e",
    "Clyde McBride": "4e3d811cbecb43d2ad5efc90cd20102c",
    "Arnold": "d78b1d40b8a04394b292588cefd760ac",
}
NPC_NAMES = ["Christina", "Clyde McBride", "Arnold"]

# ---------------------------------------------------------------------------
# Vanna White (Ashley chose Miranda Cosgrove, 2026-12-01 evening).
#
# Vanna is NOT a contestant and NOT an NPC: she is not in
# NPC_VOICES or NPC_NAMES, she has no bank, no turn and no
# place in the Bonus Round. Her job is the one she has on
# the show -- she shows the letters on the board. When a
# letter is revealed (a toss-up letter, a bought letter,
# or an NPC's letter), Vanna says so in her own voice.
# Her voice is the public Fish Audio model "Miranda
# Cosgrove (2003-2004)", id faa5af225825440b872fdbec54e9d6f6
# (public, trained, English, tags neutral/young, verified
# 2026-12-01 with the Fish Audio helper via get-model;
# it is NOT one of Ashley's own voices), display name
# Vanna. Hear-first sample:
# ~/workspace/miranda-cosgrove-vanna-wheel-sample.mp3
# ("Hi, I'm Vanna! I'm ready to play Wheel of Fortune.
# I hope I get to show the letters on the board!").
# Ram was tried as Vanna first and Ashley said she was a
# little bit too young; Rooth was also sampled as Vanna,
# but Rooth is saved for Ashley's other projects, NOT
# this game -- do not use Rooth as Vanna here. Same key /
# fallback pattern as Pat and the NPCs: key from
# fish_audio_key.txt or FISH_AUDIO_API_KEY, Windows voice
# fallback, key never logged. speak_text_vanna() is the
# thin wrapper, and WheelGame.vanna_reveal_text() /
# vanna_tossup_text() build her lines so the GUI only
# has to speak them.
# ---------------------------------------------------------------------------
VANNA_NAME = "Vanna"
VANNA_VOICE_ID = "faa5af225825440b872fdbec54e9d6f6"  # Miranda Cosgrove (2003-2004)
VANNA_SAMPLE_FILE = "miranda-cosgrove-vanna-wheel-sample.mp3"
# Letter frequency order for NPC guesses (most common first).
# Consonants and vowels are kept separate so an NPC can buy
# the right kind of letter for the money it has.
NPC_CONSONANT_ORDER = "RSTLNC DPMHGBFYWKVXZJQ".replace(" ", "")
NPC_VOWEL_ORDER = "EAOIU"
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


def speak_text_fish(text, reference_id, on_failed=None,
                    _opener=None, _play=None):
    """Speak text in any Fish Audio voice, if possible.

    Generic version of speak_text_pat: same key, same
    fallback, same background thread, only the voice id
    changes. Returns (True, None) when an attempt has
    started, or (False, reason) when Fish Audio is not
    available right now and the caller should fall back
    to the Windows voice. The reason is plain words and
    never contains the key. _opener / _play are test
    hooks only.
    """
    if not text:
        return (False, "There is no text to read.")
    api_key = _load_fish_audio_key()
    if not api_key:
        return (False, "Fish Audio needs the key file - using "
                       "the Windows voice for now")
    if not SOUND_AVAILABLE:
        return (False, "Fish Audio needs sound on this PC - "
                       "using the Windows voice for now")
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
            on_failed("The Fish Audio voice file could not "
                      "play on this PC - using the Windows "
                      "voice for now")

    try:
        threading.Thread(target=_run, daemon=True).start()
        return (True, None)
    except Exception:
        return (False, "The Fish Audio voice could not start - "
                       "using the Windows voice for now")


def speak_text_pat(text, on_failed=None, _opener=None, _play=None):
    """Speak text in Pat Sajak's Fish Audio voice, if possible.

    Same behaviour as before; now a thin wrapper around
    speak_text_fish with Pat's reference id, so Pat's
    callers do not change.
    """
    return speak_text_fish(
        text, _load_pat_reference_id(), on_failed=on_failed,
        _opener=_opener, _play=_play)


def speak_text_npc(text, npc_name, on_failed=None,
                   _opener=None, _play=None):
    """Speak text in one NPC's Fish Audio voice, if possible.

    npc_name is "Christina", "Clyde McBride" or "Arnold".
    Returns (True, None) when an attempt has started, or
    (False, reason) when that NPC's voice is not available
    right now -- unknown name, no key file, no sound, no
    internet -- and the caller should fall back to the
    Windows voice. The reason never contains the key.
    """
    reference_id = NPC_VOICES.get(npc_name or "")
    if not reference_id:
        return (False, "There is no voice for that NPC - "
                       "using the Windows voice for now")
    return speak_text_fish(
        text, reference_id, on_failed=on_failed,
        _opener=_opener, _play=_play)


def speak_text_vanna(text, on_failed=None,
                     _opener=None, _play=None):
    """Speak text in Vanna's Fish Audio voice, if possible.

    Vanna is Miranda Cosgrove (2003-2004), voice id
    VANNA_VOICE_ID -- she is the board, not a contestant,
    so she is not looked up in NPC_VOICES. Same behaviour
    as speak_text_npc otherwise: returns (True, None) when
    an attempt has started, or (False, reason) when her
    voice is not available right now -- no key file, no
    sound, no internet -- and the caller should fall back
    to the Windows voice. The reason never contains the key.
    """
    return speak_text_fish(
        text, VANNA_VOICE_ID, on_failed=on_failed,
        _opener=_opener, _play=_play)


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
# Chant volume, 2026-12-01 evening: Ashley asked for the
# chant turned up so she can hear it before she plays.
# 1.0 is full volume, the loudest pygame Sound volume
# allows, and the chant plays first, alone, so nothing
# else is playing over it or ducking it down.
CHANT_VOLUME = 1.0
SOLVE_MUSIC_FILE = "Solve Music.mp3"
# Puzzle sound: plays once when Start Game puts the puzzle
# board up, as the cue that the puzzle is in play. Not for
# solving (Solve Music) and not for next scene (Next Scene
# Groove).
PUZZLE_FILE = "Puzzle.mp3"
# Spin sound: wheel.mp3 (6.49 sec) matches the ~6.5 second
# spin, so it is the spin sound in on_spin.
SPIN_WHEEL_FILE = "wheel.mp3"
# Second-round spin sound: Wheel2.mp3, verified in Sounds/
# on GitHub at head b7612f6 (155,708 bytes). There is no
# WAV copy of it, so it plays as an MP3 through
# mixer.Sound, with the generated ticks as fallback if
# that fails. Used for Round 2 spins only.
SPIN_WHEEL_FILE2 = "Wheel2.mp3"
# Clock sounds: Clock1.mp3 and Clock2.mp3 are in Sounds/
# on GitHub (152,972 / 178,892 bytes). Clock1.mp3 plays
# for the Bonus Round's 10-second solve (see
# on_bonus_solve). Clock2.mp3 is not wired in; it is an
# alternate clock sound, and no use for it is guessed.
CLOCK1_FILE = "Clock1.mp3"
CLOCK2_FILE = "Clock2.mp3"
# Bonus Round prize: $25,000, the lowest envelope prize
# on the show's bonus wheel.
BONUS_PRIZE = 25000
# Every other file sound in Sounds/, wired in below.
# Next Scene Groove: removed at Ashley's request, not
# played anywhere. The file stays in Sounds/.
BANKRUPT_FILE = "Bankrupt.mp3"
BELL_FILE = "Bell for right answer.mp3"
WRONG_FILE = "Wrong Answer.mp3"
END_CREDITS_FILE = "End Credits.mp3"
# Sounds/Wheel2.mp3 is wired in for Round 2 spins
# (SPIN_WHEEL_FILE2 above). Clock1.mp3 is wired in for
# the Bonus Round's 10-second solve; Clock2.mp3 is an
# alternate clock sound and is not wired in.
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
TRIPLE_TOSSUP_PRIZE = 2000


class WheelGame:
    def __init__(self):
        self.players = []           # [{"name": str, "bank": int}, ...]
        self.current = 0
        self.spun = False           # has the current player spun this turn
        self.must_pass = False      # bankrupt / bankruptcy / wrong solve
        self.game_over = False
        self.winner = None          # player index, or None
        # Round 1 tracking: Round 1 is a proper separate round.
        # round_over / round_winner end Round 1 only; they do
        # not end the whole game and do not start Round 2
        # (Round 2 is started by hand, with its Start button).
        self.round_number = 0       # 0 = no round started, 1 = Round 1
        self.round_over = False
        self.round_winner = None    # player index, or None
        self.round_start_banks = []
        # Mystery wedge (Round 2 only): the wedge landed on,
        # or None. Set by spin(), cleared by a wrong letter,
        # by resolve_mystery(), by solving, or by passing.
        # mystery_letter_count is how many times the guessed
        # letter appeared, for the "$1,000 per letter" choice.
        self.mystery_pending = None  # "MYSTERY_10000" / "MYSTERY_BANKRUPT"
        self.mystery_letter = None
        self.mystery_letter_count = 0
        # Express wedge (Round 3 only): True after landing on
        # EXPRESS, until the next letter guess decides it.
        # express_letter / express_letter_count are the
        # guessed letter and how many times it appeared, for
        # the "$1,000 per letter" Express choice. express_active
        # is True while Express mode is on: letters are then
        # $1,000 per letter without spinning, and a wrong
        # letter in Express mode is Bankrupt.
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        # Prize Puzzle (Round 3): True when the Round 3
        # winner has won the prize as well as the bank.
        self.prize_won = False
        # Speed-up (Round 4 only): the host spins, then
        # players guess letters for free. speedup_value is
        # the host's spin value; a correct letter adds that
        # value for each time it appears, a wrong letter
        # passes the turn.
        self.speedup_active = False
        self.speedup_value = 0
        # Bonus Round: bonus_active while the bonus puzzle
        # is in play, bonus_player is the player playing it
        # (most money after Round 4), bonus_won is True
        # when the bonus puzzle is solved in time.
        # bonus_consonants / bonus_vowel are the picks:
        # 3 consonants and 1 vowel, then 10 seconds to solve.
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.bonus_consonants = []
        self.bonus_vowel = None
        self.bonus_seconds_left = 10
        self.category = ""
        self.phrase = ""            # uppercase, single spaces
        self.positions_revealed = []  # one bool per character (spaces: True)
        self.letters_on_board = set()  # letters currently visible
        self.spins = 0
        self.letters_bought = 0
        self.solves_attempted = 0
        # Letters already guessed in the current phrase
        # (right or wrong), so an NPC never guesses the
        # same letter twice in one phrase. Cleared whenever
        # a new phrase starts (see _new_phrase).
        self.guessed_letters = set()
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
        # Which toss-up is running: number 1 or 2 for the
        # opening toss-ups, 1-3 for the Triple Toss-Up.
        # tossup_kind is "opening" or "triple"; tossup_prize
        # is $1,000 for the opening toss-ups, $2,000 for
        # each Triple Toss-Up. tossup1_winner / tossup2_winner
        # remember the opening winners, so Toss-Up 2 can fall
        # back to the Toss-Up 1 winner if nobody solves it.
        # triple_index is 0-2 for the three Triple Toss-Ups,
        # triple_winners lists their winners in order,
        # triple_done is True once all three are finished.
        self.tossup_number = 1
        self.tossup_kind = "opening"
        self.tossup_prize = TOSSUP_PRIZE
        self.tossup1_winner = None
        self.tossup2_winner = None
        self.triple_index = 0
        self.triple_winners = []
        self.triple_started = False
        self.triple_done = False

    def tossup_label(self):
        """Plain name for the toss-up now running, for
        NVDA / feedback: "Toss-Up 1", "Toss-Up 2", or
        "Triple Toss-Up 1 of 3" (and 2 / 3 of 3)."""
        if self.tossup_kind == "triple":
            return ("Triple Toss-Up "
                    f"{self.triple_index + 1} of 3")
        return f"Toss-Up {self.tossup_number}"

    def in_game(self):
        return bool(self.players)

    def _new_phrase(self):
        """Clear the guessed-letter list for a new phrase."""
        self.guessed_letters = set()

    def start_game(self, names):
        # Start Game now starts a toss-up first, then the
        # main phrase. See start_tossup / start_main_phrase.
        self.players = [{"name": n, "bank": 0, "is_npc": False,
                         "voice_id": None} for n in names]
        self.guessed_letters = set()
        self.current = 0
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 0
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = []
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = False
        self.speedup_value = 0
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.bonus_consonants = []
        self.bonus_vowel = None
        self.bonus_seconds_left = 10
        self.category = ""
        self.phrase = ""
        self.positions_revealed = []
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0
        self.solves_attempted = 0
        self.tossup_number = 1
        self.tossup_kind = "opening"
        self.tossup_prize = TOSSUP_PRIZE
        self.tossup1_winner = None
        self.tossup2_winner = None
        self.triple_index = 0
        self.triple_winners = []
        self.triple_started = False
        self.triple_done = False
        self.start_tossup()

    # ----- NPC competitors: Christina, Clyde McBride, Arnold -----
    # Ashley is the human player (player 0). The three NPCs
    # are players 1-3, each with its own Fish Audio voice
    # (see NPC_VOICES). They play the same game, with the
    # same banks, turns and lockouts as a human player.
    # They do NOT peek at the hidden phrase: they guess
    # letters in frequency order (npc_next_letter) and only
    # solve when almost every letter is already revealed
    # (npc_should_solve). npc_take_turn does ONE step at a
    # time -- spin, buy, solve, pass, buzz, or wait -- so
    # the GUI can narrate each step and Pat can read the
    # board between steps, instead of the whole NPC turn
    # happening silently in one go.

    def is_npc(self, player_index):
        """True when that player is an NPC, not Ashley."""
        try:
            return bool(self.players[player_index].get("is_npc"))
        except Exception:
            return False

    def npc_voice_id(self, player_index):
        """That NPC's Fish Audio voice id, or None."""
        try:
            player = self.players[player_index]
        except Exception:
            return None
        if player.get("voice_id"):
            return player["voice_id"]
        return NPC_VOICES.get(player.get("name", ""))

    def start_game_with_npcs(self, human_name="Ashley"):
        """Start a game: Ashley plus the three NPCs.

        Player 0 is Ashley (human). Players 1-3 are
        Christina, Clyde McBride and Arnold, in that
        order, each with its own voice id. Then Toss-Up 1
        starts, as in start_game. Returns the players.
        """
        name = (human_name or "Ashley").strip() or "Ashley"
        self.start_game([name] + NPC_NAMES)
        for i, npc_name in enumerate(NPC_NAMES, start=1):
            self.players[i]["is_npc"] = True
            self.players[i]["voice_id"] = NPC_VOICES[npc_name]
        return self.players

    # ----- Vanna: the board, not a contestant -----
    # Vanna never appears in self.players. These two
    # methods only build her spoken lines; the GUI speaks
    # them in her voice (speak_text_vanna). count is how
    # many times the letter appears on the board.

    def vanna_reveal_text(self, letter, count):
        """Vanna's line when a letter is guessed / bought.

        One letter: "Vanna shows the letter R. There is 1
        R on the board." Several: "There are 3 Rs on the
        board." None: "Vanna shows the board. There is no
        R on the board." Empty letter or a bad count gives
        "" so nothing is spoken.
        """
        try:
            letter = (letter or "").strip().upper()
            count = int(count)
        except Exception:
            return ""
        if not letter or count < 0:
            return ""
        if count == 0:
            return ("Vanna shows the board. There is no "
                    + letter + " on the board.")
        if count == 1:
            return ("Vanna shows the letter " + letter
                    + ". There is 1 " + letter
                    + " on the board.")
        return ("Vanna shows the letter " + letter
                + ". There are " + str(count) + " "
                + letter + "s on the board.")

    def vanna_tossup_text(self, letter):
        """Vanna's line when a toss-up letter is revealed."""
        letter = (letter or "").strip().upper()
        if not letter:
            return ""
        return "Vanna shows the letter " + letter + "."

    def npc_next_letter(self):
        """The next letter an NPC should guess, by frequency.

        Most common English letters first, skipping letters
        already on the board and letters already guessed in
        this phrase. Returns None when every letter has
        been tried.
        """
        order = "ETAOINSHRDLUCMWFGYPBVKJXQZ"
        for letter in order:
            if letter not in self.letters_on_board \
                    and letter not in self.guessed_letters:
                return letter
        return None

    def npc_should_solve(self):
        """True when an NPC should try to solve the phrase.

        Only when 2 or fewer letters are still hidden, so
        the NPC is solving from a nearly full board, not
        guessing blind. Returns False with no phrase in play.
        """
        if not self.phrase or self.tossup_active:
            return False
        hidden = sum(
            1 for ch, rev in zip(self.phrase,
                                 self.positions_revealed)
            if ch != " " and not rev)
        return hidden <= 2

    def npc_tossup_should_buzz(self):
        """True when an NPC should buzz in on a toss-up.

        Only once at least 3 letters are revealed and at
        least half the toss-up phrase is showing, so the
        NPC is buzzing because it can read most of the
        phrase, not at random.
        """
        if not self.tossup_active:
            return False
        total = sum(1 for ch in self.tossup_phrase if ch != " ")
        revealed = sum(
            1 for ch, rev in zip(self.tossup_phrase,
                                 self.tossup_revealed)
            if ch != " " and rev)
        return revealed >= 3 and revealed * 2 >= total

    def npc_bonus_choose_letters(self):
        """An NPC's Bonus Round picks: 3 consonants, 1 vowel.

        Picks by frequency, skipping R, S, T, L, N, E and
        any letter already on the board. Returns
        (consonants, vowel) -- the vowel may be None if
        every vowel is already on the board.
        """
        consonants = []
        for letter in NPC_CONSONANT_ORDER:
            if len(consonants) >= 3:
                break
            if letter in self.letters_on_board:
                continue
            count = self.bonus_pick_consonant(letter)
            if count is not None:
                consonants.append(letter)
        vowel = None
        for letter in NPC_VOWEL_ORDER:
            if letter in self.letters_on_board:
                continue
            count = self.bonus_pick_vowel(letter)
            if count is not None:
                vowel = letter
                break
        return consonants, vowel

    def npc_take_turn(self):
        """Take ONE automated step for the current NPC.

        Returns a plain dict describing what happened, so
        the GUI can say it out loud in that NPC's voice:
        {"action": "spin"/"buy"/"solve"/"pass"/"buzz"/
        "wait"/"mystery"/"express"/"bonus_picks"/
        "bonus_solve"/"locked_out"/"not_npc"/"none",
        "player": index, "name": str, ...}. The GUI calls
        this again after each step until the turn passes
        to Ashley, the round ends, or the NPC waits (in a
        toss-up, until more letters are revealed).
        """
        if not self.in_game():
            return {"action": "none", "player": self.current,
                    "name": ""}
        player_index = self.current
        name = self.players[player_index]["name"]
        if not self.is_npc(player_index):
            return {"action": "not_npc", "player": player_index,
                    "name": name}
        if self.game_over or self.round_over:
            return {"action": "none", "player": player_index,
                    "name": name}
        # --- Toss-up: buzz when enough is showing, else wait.
        if self.tossup_active:
            if player_index in self.tossup_out:
                return {"action": "locked_out",
                        "player": player_index, "name": name}
            if not self.npc_tossup_should_buzz():
                return {"action": "wait", "player": player_index,
                        "name": name}
            solved = self.solve_tossup(self.tossup_phrase,
                                       player_index)
            return {"action": "buzz", "player": player_index,
                    "name": name, "solved": solved,
                    "prize": self.tossup_prize}
        # --- Bonus Round: only the richest player plays, alone.
        if self.bonus_active:
            if self.bonus_player != player_index:
                return {"action": "none", "player": player_index,
                        "name": name}
            if not self.bonus_ready_to_solve():
                consonants, vowel = \
                    self.npc_bonus_choose_letters()
                return {"action": "bonus_picks",
                        "player": player_index, "name": name,
                        "consonants": consonants, "vowel": vowel}
            solved = self.bonus_solve(self.phrase,
                                      elapsed_seconds=5)
            return {"action": "bonus_solve",
                    "player": player_index, "name": name,
                    "solved": solved}
        # --- Must pass (Bankrupt, wrong solve, and so on).
        if self.must_pass:
            self.pass_turn()
            return {"action": "pass", "player": player_index,
                    "name": name, "reason": "must_pass"}
        # --- Mystery wedge waiting: guess a free letter, take
        # the safe $1,000 per letter (never turn it over).
        if self.mystery_pending:
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            if count is None:
                count = 0
            result = None
            if count > 0:
                result = self.resolve_mystery("take")
            return {"action": "mystery", "player": player_index,
                    "name": name, "letter": letter,
                    "count": count, "result": result}
        # --- Express wedge waiting: guess a free letter,
        # then continue normally (never risk Express mode).
        if self.express_pending:
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            if count is None:
                count = 0
            result = None
            if count > 0:
                result = self.resolve_express("normal")
            return {"action": "express", "player": player_index,
                    "name": name, "letter": letter,
                    "count": count, "result": result}
        # --- Express mode on: guess letters at $1,000 each.
        if self.express_active:
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            return {"action": "buy", "player": player_index,
                    "name": name, "letter": letter,
                    "count": 0 if count is None else count,
                    "bank": self.players[player_index]["bank"],
                    "express_active": True}
        # --- Round 4 speed-up: host spins, then free guesses.
        if self.round_number == 4 and self.speedup_active:
            if not self.spun:
                kind, value = self.spin()
                return {"action": "spin", "player": player_index,
                        "name": name, "kind": kind, "value": value}
            if self.speedup_value <= 0:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "must_pass"}
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            return {"action": "buy", "player": player_index,
                    "name": name, "letter": letter,
                    "count": 0 if count is None else count,
                    "bank": self.players[player_index]["bank"],
                    "speedup": True}
        # --- Almost solved: solve from a nearly full board.
        if self.npc_should_solve():
            solved = self.attempt_solve(self.phrase)
            return {"action": "solve", "player": player_index,
                    "name": name, "solved": solved}
        # --- Normal turn: spin first, then buy one letter.
        if not self.spun:
            kind, value = self.spin()
            return {"action": "spin", "player": player_index,
                    "name": name, "kind": kind, "value": value}
        letter = self.npc_next_letter()
        if letter is None:
            self.pass_turn()
            return {"action": "pass", "player": player_index,
                    "name": name, "reason": "no_letter"}
        bank = self.players[player_index]["bank"]
        if letter in VOWELS:
            if bank < 100:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "cannot_afford"}
            count = self.buy_vowel(letter)
        else:
            if bank < 250:
                # Try a vowel instead, if one is left and
                # affordable; otherwise pass the turn.
                vowel = None
                for cand in NPC_VOWEL_ORDER:
                    if cand not in self.letters_on_board \
                            and cand not in self.guessed_letters:
                        vowel = cand
                        break
                if vowel is not None and bank >= 100:
                    count = self.buy_vowel(vowel)
                    return {"action": "buy", "player": player_index,
                            "name": name, "letter": vowel,
                            "count": 0 if count is None else count,
                            "bank": self.players[player_index]["bank"]}
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "cannot_afford"}
            count = self.buy_consonant(letter)
        if count is None:
            self.pass_turn()
            return {"action": "pass", "player": player_index,
                    "name": name, "reason": "cannot_afford"}
        return {"action": "buy", "player": player_index,
                "name": name, "letter": letter,
                "count": count,
                "bank": self.players[player_index]["bank"]}

    def start_tossup(self, number=1, kind="opening"):
        """Pick a toss-up phrase and start the toss-up.

        number is 1 or 2 for the opening toss-ups, 1-3 for
        the Triple Toss-Up. kind is "opening" ($1,000) or
        "triple" ($2,000). Every toss-up picks a fresh
        category and phrase from CATEGORY_PHRASES, so
        every toss-up has a category for Pat to announce
        and for NVDA to show. Called with no arguments
        it starts Toss-Up 1, as before.
        """
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        self.tossup_category = category
        self.tossup_phrase = phrase
        self.tossup_revealed = [ch == " " for ch in phrase]
        self.tossup_out = set()
        self.tossup_winner = None
        self.tossup_buzzer = None
        self.tossup_number = number
        self.tossup_kind = kind
        self.tossup_prize = (TRIPLE_TOSSUP_PRIZE
                             if kind == "triple" else TOSSUP_PRIZE)
        self.tossup_active = True
        self._new_phrase()

    def start_tossup_2(self):
        """Start Toss-Up 2, after Toss-Up 1 ends.

        Remembers the Toss-Up 1 winner first, so Round 1
        can fall back to them if nobody solves Toss-Up 2.
        """
        self.tossup1_winner = self.tossup_winner
        self.start_tossup(number=2, kind="opening")

    def start_triple_tossup(self):
        """Start the Triple Toss-Up, after Round 3 is solved.

        Three $2,000 toss-ups in a row, each with a fresh
        category and phrase. The first one starts here.
        """
        self.triple_started = True
        self.triple_done = False
        self.triple_index = 0
        self.triple_winners = []
        self.start_tossup(number=1, kind="triple")

    def start_next_triple_tossup(self):
        """Start the next Triple Toss-Up, or finish.

        Returns True if another Triple Toss-Up started,
        False if all three are done (triple_done is then
        True and the toss-up is no longer active).
        """
        if self.triple_index >= 2:
            self.triple_done = True
            self.tossup_active = False
            return False
        self.triple_index += 1
        self.start_tossup(number=self.triple_index + 1,
                          kind="triple")
        return True

    def finish_triple_tossup(self):
        """Mark the Triple Toss-Up finished, after the
        third one ends. Round 4 can then start."""
        self.triple_done = True
        self.tossup_active = False

    def current_puzzle_category(self):
        """Category of the puzzle now in play, for Pat
        and for NVDA: the toss-up category while a
        toss-up is running, else the round category."""
        if self.tossup_active:
            return self.tossup_category
        return self.category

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

        A correct solve wins the toss-up prize for that
        player ($1,000 for Toss-Up 1 and Toss-Up 2,
        $2,000 for each Triple Toss-Up) and ends that
        toss-up. The winner is remembered: Toss-Up 1 /
        Toss-Up 2 winners for starting Round 1, Triple
        Toss-Up winners in order for starting Round 4.
        A wrong solve locks that player out of this
        toss-up only; if every player is locked out,
        the toss-up ends with no winner.
        """
        self.solves_attempted += 1
        if normalize_phrase(text) == self.tossup_phrase:
            self.tossup_winner = player_index
            self.players[player_index]["bank"] += self.tossup_prize
            if self.tossup_kind == "triple":
                self.triple_winners.append(player_index)
            elif self.tossup_number == 1:
                self.tossup1_winner = player_index
            else:
                self.tossup2_winner = player_index
            self.tossup_active = False
            return True
        self.tossup_out.add(player_index)
        if len(self.tossup_out) >= len(self.players):
            self.tossup_active = False
            self.tossup_winner = None
        return False

    def start_round_1(self):
        """Start Round 1, after Toss-Up 2 ends.

        Round 1 is a proper separate round: round_number = 1,
        round_over = False. It starts with the Toss-Up 2
        winner; if nobody solved Toss-Up 2, the Toss-Up 1
        winner starts it, or player 0 if nobody solved
        either toss-up. Picks a fresh category and phrase
        for Round 1 only.
        """
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        if self.tossup2_winner is not None:
            starter = self.tossup2_winner
        elif self.tossup1_winner is not None:
            starter = self.tossup1_winner
        elif self.tossup_winner is not None:
            starter = self.tossup_winner
        else:
            starter = 0
        self.current = starter
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 1
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_main_phrase(self):
        """Pick the main phrase, after the toss-up ends.

        Kept as the Round 1 entry point: it starts Round 1.
        """
        self.start_round_1()

    def start_round_2(self):
        """Start Round 2, after Round 1 is solved.

        Round 2 is a proper separate round: round_number = 2,
        round_over = False. It starts with the Round 1 winner
        (the solver starts the next round, as on the show).
        No Toss-Up 2 is needed to start Round 2. Picks a
        fresh category and phrase for Round 2 only, keeps
        the banks as they stand, and clears any Mystery
        wedge left over from Round 1 (there cannot be one,
        but it is cleared so Round 2 starts clean).
        """
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        self.current = (self.round_winner
                        if self.round_winner is not None else 0)
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 2
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_round_3(self):
        """Start Round 3, after Round 2 is solved.

        Round 3 is a proper separate round: round_number = 3,
        round_over = False. It starts with the Round 2 winner
        (the solver starts the next round, as on the show).
        Round 3 is the Prize Puzzle round: the winner wins a
        prize as well as keeping the bank (see prize_won,
        set when the Round 3 phrase is solved). Its wheel
        is mostly $500 to $900 with a top wedge of $3,500,
        and it adds the Express wedge. Picks a fresh category
        and phrase for Round 3 only, keeps the banks as they
        stand, and clears any Mystery / Express wedge left
        over from Round 2.
        """
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        self.current = (self.round_winner
                        if self.round_winner is not None else 0)
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 3
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = False
        self.speedup_value = 0
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_round_4(self):
        """Start Round 4, after the Triple Toss-Up ends.

        Round 4 is a proper separate round: round_number = 4,
        round_over = False. It starts with the winner of
        the third Triple Toss-Up; if nobody solved the
        third one, it starts with the Round 3 winner.
        Round 4 is the speed-up round: the host spins
        (see host_spin), then players take turns guessing
        letters for free, each correct letter worth the
        host's spin value. Its wheel is mostly $500 to
        $900 with a top wedge of $5,000. Picks a fresh
        category and phrase for Round 4 only, keeps the
        banks as they stand.
        """
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        if self.triple_done and self.triple_winners:
            starter = self.triple_winners[-1]
        elif self.round_winner is not None:
            starter = self.round_winner
        else:
            starter = 0
        self.current = starter
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 4
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = True
        self.speedup_value = 0
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_bonus_round(self):
        """Start the Bonus Round, after Round 4 is solved.

        The Bonus Round is played alone by the player with
        the most total money after Round 4 (first player
        wins a tie). It picks a fresh category and phrase,
        and R, S, T, L, N, E are already filled in on the
        board. The player then picks 3 more consonants and
        1 vowel (see bonus_pick_consonant / bonus_pick_vowel),
        and then has 10 seconds to solve (see bonus_solve).
        Solving wins the $25,000 bonus prize. Sets
        round_number = 5 so the wheel, spin and buy rules
        for the main rounds do not apply here.
        """
        if not self.players:
            return None
        bonus_player = max(
            range(len(self.players)),
            key=lambda i: self.players[i]["bank"])
        category = random.choice(list(CATEGORY_PHRASES))
        phrase = random.choice(CATEGORY_PHRASES[category])
        self.current = bonus_player
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 5
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = False
        self.speedup_value = 0
        self.bonus_active = True
        self.bonus_player = bonus_player
        self.bonus_won = False
        self.bonus_consonants = []
        self.bonus_vowel = None
        self.bonus_seconds_left = 10
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [
            ch == " " or ch in "RSTLNE" for ch in phrase]
        self.letters_on_board = set(
            ch for ch in phrase if ch in "RSTLNE")
        self.spins = 0
        self.letters_bought = 0
        return bonus_player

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
        """One of: none, over, round_over, must_pass, revealed,
        not_spun, spun, bonus."""
        if not self.in_game():
            return "none"
        if self.game_over:
            return "over"
        if self.bonus_active:
            return "bonus"
        if self.round_over:
            return "round_over"
        if self.must_pass:
            return "must_pass"
        c, v = self.hidden_counts()
        if c == 0 and v == 0:
            return "revealed"
        if not self.spun:
            return "not_spun"
        return "spun"

    def host_spin(self):
        """The host spins in Round 4 (speed-up).

        Returns (kind, value) as spin() does, but adds no
        money yet: the value is kept in speedup_value, and
        each correct letter guessed after it adds that value
        for each time the letter appears (see buy_consonant
        / buy_vowel). A Bankrupt / Bankruptcy wedge wipes
        the bank and passes the turn. Refused, returning
        ("none", 0), when a round is over, the game is over,
        the turn must pass, the toss-up is running, a
        Mystery / Express wedge is waiting, or the host
        has already spun for this turn (spun is True).
        """
        if self.round_number != 4 or self.round_over \
                or self.game_over or self.must_pass \
                or self.tossup_active or self.mystery_pending \
                or self.express_pending or self.express_active \
                or self.spun:
            return ("none", 0)
        self.spins += 1
        space = random.choice(wheel_spaces_for_round(4))
        if isinstance(space, str):
            self.players[self.current]["bank"] = 0
            self.spun = True
            self.speedup_value = 0
            self.must_pass = True
            return ("special", space)
        self.speedup_value = space
        self.spun = True
        return ("dollars", space)

    def spin(self):
        """Spin the wheel. Returns (kind, value) where kind is
        'dollars', 'special', 'mystery' or 'express'. Returns
        ("none", 0) and changes nothing when a round is over,
        the game is over, the turn must pass, the toss-up is
        still running, a Mystery wedge is still waiting for
        its letter, or Express mode is on. In Round 4 this
        is the host's spin (see host_spin): no money is added
        yet, the value is kept for the speed-up guesses.
        The wheel used is the current round's wheel: Round 4
        uses WHEEL_SPACES_ROUND4 (top $5,000), Round 3 uses
        WHEEL_SPACES_ROUND3 (top $3,500, Express wedge),
        Round 2 uses WHEEL_SPACES_ROUND2 (top $3,500,
        Mystery wedges), Round 1 uses WHEEL_SPACES
        (top $2,500). A Mystery wedge sets mystery_pending
        and changes no money yet: the next letter guess
        decides it (see resolve_mystery). An Express wedge
        sets express_pending the same way (see
        resolve_express)."""
        if self.bonus_active:
            return ("none", 0)
        if self.round_number == 4:
            return self.host_spin()
        if self.round_over or self.game_over or self.must_pass \
                or self.tossup_active or self.mystery_pending \
                or self.express_pending or self.express_active:
            return ("none", 0)
        self.spins += 1
        space = random.choice(wheel_spaces_for_round(self.round_number))
        if isinstance(space, str) and space.startswith("MYSTERY"):
            # Mystery wedge (Round 2 only): no money yet,
            # no bank wipe, no pass. The next letter guess
            # decides it.
            self.mystery_pending = space
            self.mystery_letter = None
            self.mystery_letter_count = 0
            self.spun = True
            return ("mystery", space)
        if isinstance(space, str) and space == "EXPRESS":
            # Express wedge (Round 3 only): no money yet,
            # no bank wipe, no pass. The next letter guess
            # decides it.
            self.express_pending = True
            self.express_letter = None
            self.express_letter_count = 0
            self.spun = True
            return ("express", space)
        if isinstance(space, str):
            # Bankrupt or Bankruptcy: wipe the bank, turn must pass.
            self.players[self.current]["bank"] = 0
            self.spun = True
            self.must_pass = True
            return ("special", space)
        self.players[self.current]["bank"] += space
        self.spun = True
        return ("dollars", space)

    def resolve_express(self, choice):
        """Settle an Express wedge after a correct letter guess.

        choice is "express" or "normal". "express" turns
        Express mode on and adds $1,000 for each time the
        guessed letter appeared. "normal" keeps the revealed
        letters, adds no money for that letter, and plays
        on normally. Returns ("express", amount) or
        ("normal", 0), or None if no Express wedge is
        waiting, or no correct letter has been guessed for
        it yet. The wedge is cleared either way, except
        that "express" leaves express_active on."""
        if not self.express_pending or self.express_letter_count <= 0:
            return None
        count = self.express_letter_count
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        if choice == "express":
            amount = 1000 * count
            self.players[self.current]["bank"] += amount
            self.express_active = True
            return ("express", amount)
        if choice == "normal":
            return ("normal", 0)
        return None

    def resolve_mystery(self, choice):
        """Settle a Mystery wedge after a correct letter guess.

        choice is "take" or "turn". "take" adds $1,000 for
        each time the guessed letter appeared. "turn" reveals
        what is underneath: $10,000 for MYSTERY_10000, or
        Bankrupt (bank wiped, turn must pass) for
        MYSTERY_BANKRUPT. Returns (kind, value) -- ("take",
        amount), ("turn", 10000) or ("turn", "BANKRUPT") --
        or None if no Mystery wedge is waiting, or no
        correct letter has been guessed for it yet. The
        wedge is cleared either way it is settled."""
        if not self.mystery_pending or self.mystery_letter_count <= 0:
            return None
        wedge = self.mystery_pending
        count = self.mystery_letter_count
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        if choice == "take":
            amount = 1000 * count
            self.players[self.current]["bank"] += amount
            return ("take", amount)
        if choice == "turn":
            if wedge == "MYSTERY_10000":
                self.players[self.current]["bank"] += 10000
                return ("turn", 10000)
            # MYSTERY_BANKRUPT underneath: bank wiped, pass.
            self.players[self.current]["bank"] = 0
            self.must_pass = True
            return ("turn", "BANKRUPT")
        return None

    def _reveal(self, letter):
        count = 0
        for i, ch in enumerate(self.phrase):
            if ch == letter and not self.positions_revealed[i]:
                self.positions_revealed[i] = True
                count += 1
        self.letters_on_board.add(letter)
        return count

    def buy_consonant(self, letter):
        """Buy a consonant for $250. Returns number of letters
        revealed, or None when the buy is not allowed (a round
        is over, toss-up running, or not enough money) -- the bank
        is never taken below $0. EXCEPTIONS: when a Mystery
        wedge is waiting (Round 2), this guess is FREE -- it
        is the Mystery letter guess, not a purchase -- and it
        sets mystery_letter_count for resolve_mystery(). A
        wrong Mystery guess (0 letters) clears the wedge.
        When an Express wedge is waiting (Round 3), this
        guess is also FREE, and it sets express_letter_count
        for resolve_express(). A wrong Express guess clears
        the wedge. When Express mode is ON, a correct letter
        adds $1,000 for each time it appears, and a wrong
        letter is Bankrupt (bank wiped, turn must pass).
        In Round 4 (speed-up), a guess after the host's spin
        is FREE: a correct letter adds the host's spin value
        for each time it appears, a wrong letter passes the
        turn. A guess before the host spins is refused."""
        if self.round_over or self.game_over or self.tossup_active \
                or self.bonus_active:
            return None
        if isinstance(letter, str) and len(letter) == 1:
            self.guessed_letters.add(letter.upper())
        if self.mystery_pending:
            count = self._reveal(letter)
            self.mystery_letter = letter
            self.mystery_letter_count = count
            if count == 0:
                self.mystery_pending = None
                self.mystery_letter = None
                self.mystery_letter_count = 0
            return count
        if self.express_pending:
            count = self._reveal(letter)
            self.express_letter = letter
            self.express_letter_count = count
            if count == 0:
                self.express_pending = False
                self.express_letter = None
                self.express_letter_count = 0
            return count
        if self.express_active:
            count = self._reveal(letter)
            if count == 0:
                self.players[self.current]["bank"] = 0
                self.express_active = False
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += 1000 * count
            return count
        if self.round_number == 4 and self.speedup_active:
            if self.speedup_value <= 0:
                return None
            count = self._reveal(letter)
            if count == 0:
                self.speedup_value = 0
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += \
                    self.speedup_value * count
            return count
        if self.players[self.current]["bank"] < 250:
            return None
        self.players[self.current]["bank"] -= 250
        self.letters_bought += 1
        return self._reveal(letter)

    def buy_vowel(self, letter):
        """Buy a vowel for $100. Returns number of letters
        revealed, or None when the buy is not allowed (a round
        is over, toss-up running, or not enough money) -- the bank
        is never taken below $0. EXCEPTIONS: when a Mystery
        wedge is waiting (Round 2), this guess is FREE, as
        for a consonant above. The same free-guess rule
        applies for an Express wedge waiting (Round 3),
        for Express mode (Round 3, $1,000 per letter, wrong
        letter is Bankrupt), and for the Round 4 speed-up
        (free guess after the host spins, worth the host's
        spin value per letter)."""
        if self.round_over or self.game_over or self.tossup_active \
                or self.bonus_active:
            return None
        if isinstance(letter, str) and len(letter) == 1:
            self.guessed_letters.add(letter.upper())
        if self.mystery_pending:
            count = self._reveal(letter)
            self.mystery_letter = letter
            self.mystery_letter_count = count
            if count == 0:
                self.mystery_pending = None
                self.mystery_letter = None
                self.mystery_letter_count = 0
            return count
        if self.express_pending:
            count = self._reveal(letter)
            self.express_letter = letter
            self.express_letter_count = count
            if count == 0:
                self.express_pending = False
                self.express_letter = None
                self.express_letter_count = 0
            return count
        if self.express_active:
            count = self._reveal(letter)
            if count == 0:
                self.players[self.current]["bank"] = 0
                self.express_active = False
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += 1000 * count
            return count
        if self.round_number == 4 and self.speedup_active:
            if self.speedup_value <= 0:
                return None
            count = self._reveal(letter)
            if count == 0:
                self.speedup_value = 0
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += \
                    self.speedup_value * count
            return count
        if self.players[self.current]["bank"] < 100:
            return None
        self.players[self.current]["bank"] -= 100
        self.letters_bought += 1
        return self._reveal(letter)

    def bonus_pick_consonant(self, letter):
        """Pick one Bonus Round consonant. Returns the number
        of times it appears in the bonus phrase, or None when
        the pick is not allowed: no Bonus Round running, 3
        consonants already picked, the letter is a vowel, or
        it is already on the board. A pick is free and does
        not need a spin. R, S, T, L, N, E are already on the
        board, so picking one of them is refused."""
        if not self.bonus_active:
            return None
        letter = (letter or "").strip().upper()
        if len(letter) != 1 or not letter.isalpha() \
                or letter in VOWELS or letter in self.bonus_consonants \
                or letter in self.letters_on_board \
                or len(self.bonus_consonants) >= 3:
            return None
        self.bonus_consonants.append(letter)
        return self._reveal(letter)

    def bonus_pick_vowel(self, letter):
        """Pick the Bonus Round vowel. Returns the number of
        times it appears, or None when the pick is not
        allowed: no Bonus Round running, a vowel already
        picked, or the letter is not a vowel / is already
        on the board. A pick is free."""
        if not self.bonus_active:
            return None
        letter = (letter or "").strip().upper()
        if len(letter) != 1 or not letter.isalpha() \
                or letter not in VOWELS or self.bonus_vowel is not None \
                or letter in self.letters_on_board:
            return None
        self.bonus_vowel = letter
        return self._reveal(letter)

    def bonus_ready_to_solve(self):
        """True when the 3 consonants and 1 vowel are picked."""
        return self.bonus_active \
            and len(self.bonus_consonants) == 3 \
            and self.bonus_vowel is not None

    def bonus_tick(self):
        """One second of the Bonus Round's 10-second solve.

        Returns the seconds left. At 0 the Bonus Round ends:
        bonus_active is False, game_over is True, and
        bonus_won stays False. Returns None when no Bonus
        Round is running."""
        if not self.bonus_active:
            return None
        self.bonus_seconds_left -= 1
        if self.bonus_seconds_left <= 0:
            self.bonus_seconds_left = 0
            self.bonus_active = False
            self.game_over = True
            return 0
        return self.bonus_seconds_left

    def bonus_solve(self, text, elapsed_seconds=None):
        """Try to solve the Bonus Round phrase.

        Returns True on a win: the bonus prize ($25,000) is
        added to the bonus player's bank, bonus_won is True,
        and the game ends cleanly (game_over True).
        Returns False when the picks are not finished, when
        the time is up (elapsed_seconds over 10, or the
        timer already ran out), or when the guess is wrong --
        a wrong guess ends the Bonus Round and the game.
        elapsed_seconds is the time the player took to type
        the solve; when it is not given, the timer count
        (bonus_seconds_left) decides instead."""
        if not self.bonus_active:
            return False
        if not self.bonus_ready_to_solve():
            return False
        if elapsed_seconds is not None and elapsed_seconds > 10:
            self.bonus_active = False
            self.game_over = True
            return False
        if elapsed_seconds is None and self.bonus_seconds_left <= 0:
            self.bonus_active = False
            self.game_over = True
            return False
        self.solves_attempted += 1
        if normalize_phrase(text) == self.phrase:
            self.players[self.bonus_player]["bank"] += BONUS_PRIZE
            self.bonus_won = True
            self.bonus_active = False
            self.round_over = True
            self.round_winner = self.bonus_player
            self.winner = self.bonus_player
            self.game_over = True
            return True
        self.bonus_active = False
        self.game_over = True
        return False

    def attempt_solve(self, text):
        """Try to solve the phrase. Returns True on a win.

        A correct solve ends the current round cleanly:
        round_over is True, round_winner is the solver, and
        the bank is kept. It does NOT set game_over and does
        NOT start the next round (the next round is started
        by hand, with its Start Round button). Solving a
        Round 3 phrase also wins the Prize Puzzle prize
        (prize_won True). Solving forfeits any waiting
        Mystery or Express wedge, and ends Express mode and
        the speed-up value, so they are cleared first.
        The Bonus Round has its own solve (bonus_solve);
        this one refuses while the Bonus Round is running."""
        self.solves_attempted += 1
        if self.round_over or self.game_over or self.bonus_active:
            return False
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.speedup_value = 0
        if normalize_phrase(text) == self.phrase:
            self.round_over = True
            self.round_winner = self.current
            self.winner = self.current
            if self.round_number == 3:
                self.prize_won = True
            return True
        # Wrong solve: the turn passes, but the money is kept.
        self.must_pass = True
        return False

    def pass_turn(self):
        if self.game_over or self.round_over:
            return
        # Passing forfeits any waiting Mystery or Express
        # wedge, and ends Express mode and the speed-up value.
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.speedup_value = 0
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
  Bankruptcy. A dollar amount is added to your bank. In Round 2
  there are also two Mystery wedges: land on one, guess a correct
  letter (that guess is free), and you can take $1,000 for each
  time the letter appears, or turn the wedge over -- $10,000 is
  underneath one of them, Bankrupt is underneath the other.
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
- Solving the phrase correctly wins the round you are in. You keep
  your bank. After Round 1, press Start Round 2 to play Round 2.
  After Round 2, press Start Round 3 to play Round 3. After
  Round 3, press Start Triple Toss-Up for three $2,000
  toss-ups, then press Start Round 4 to play Round 4. After
  Round 4, press Start Bonus Round to play the Bonus Round.
- The game opens with Toss-Up 1 and Toss-Up 2, each $1,000.
  The winner of Toss-Up 2 starts Round 1. Every puzzle has
  a category: Pat says the category out loud before the
  puzzle starts, and the category is shown in the game
  text, so NVDA can read it too.
- Round 3 is the Prize Puzzle round: the winner wins a prize
  as well as keeping the bank. Round 3 adds the Express wedge:
  land on it, guess a correct letter (that guess is free), and
  you can play Express -- $1,000 for each time a letter
  appears, without spinning -- or continue normally. A wrong
  letter in Express mode is Bankrupt.
- Round 4 is the speed-up round: the host spins, then players
  take turns guessing letters for free. Each correct letter is
  worth the host's spin value for each time it appears. A wrong
  letter passes the turn. The top wedge in Round 4 is $5,000.
- Bonus Round: the player with the most money plays alone.
  R, S, T, L, N and E are already on the board. Pick 3 more
  consonants and 1 vowel, then you have 10 seconds to solve.
  Solving wins the $25,000 bonus prize. The clock sound
  plays while you solve.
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
        self._npc_scheduled = False  # an NPC step is already queued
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
                  "of players and press Start Game. First come two "
                  "toss-ups for $1,000 each: letters appear one at a "
                  "time, buzz in when you know it. The winner of "
                  "Toss-Up 2 starts Round 1. Then the main game: a "
                  "category and a phrase are picked, and players take "
                  "turns spinning, buying letters, and solving. Pat "
                  "reads the board out loud automatically whenever "
                  "it changes, so you do not have to ask him. "
                  "With the NPC box ticked, you play as Ashley "
                  "with three NPCs: Christina, Clyde McBride and "
                  "Arnold, each in their own voice.",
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
            name_ctrl = wx.TextCtrl(
                panel,
                value=("Ashley" if i == 0 else f"Player {i + 1}"),
                size=(200, -1))
            name_ctrl.SetName(f"Player {i + 1} name")
            row.Add(name_ctrl, 1, wx.EXPAND | wx.LEFT, 8)
            self.name_ctrls.append(name_ctrl)
            sizer.Add(row, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        # --- NPC competitors: Ashley plus Christina, Clyde, Arnold ---
        self.npc_box = wx.CheckBox(
            panel,
            label="Play with three NPCs: Christina, Clyde "
                  "McBride and Arnold")
        self.npc_box.SetName(
            "Play with three NPCs Christina Clyde McBride and Arnold")
        self.npc_box.SetToolTip(
            "Ticked: you play as Ashley with three computer "
            "players, each in their own voice. Untick it to "
            "play with human players only, using the number "
            "of players and names above.")
        self.npc_box.SetValue(True)
        self.npc_box.Bind(wx.EVT_CHECKBOX, self.on_npc_changed)
        sizer.Add(self.npc_box, 0, wx.ALL, 8)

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

        # --- Start Round 2, after Round 1 is solved ---
        self.start_round2_button = wx.Button(
            panel, label="Start &Round 2")
        self.start_round2_button.SetName("Start Round 2")
        self.start_round2_button.SetToolTip(
            "After Round 1 is solved, start Round 2 with the "
            "Round 1 winner. Round 2 uses Wheel2 for its spins "
            "and adds the Mystery wedges."
        )
        self.start_round2_button.Bind(
            wx.EVT_BUTTON, self.on_start_round2)
        sizer.Add(self.start_round2_button, 0, wx.ALL, 8)
        self.start_round2_button.Disable()

        # --- Start Round 3, after Round 2 is solved ---
        self.start_round3_button = wx.Button(
            panel, label="Start &Round 3")
        self.start_round3_button.SetName("Start Round 3")
        self.start_round3_button.SetToolTip(
            "After Round 2 is solved, start Round 3 with the "
            "Round 2 winner. Round 3 is the Prize Puzzle round "
            "and adds the Express wedge."
        )
        self.start_round3_button.Bind(
            wx.EVT_BUTTON, self.on_start_round3)
        sizer.Add(self.start_round3_button, 0, wx.ALL, 8)
        self.start_round3_button.Disable()

        # --- Start Triple Toss-Up, after Round 3 is solved ---
        self.start_triple_button = wx.Button(
            panel, label="Start &Triple Toss-Up")
        self.start_triple_button.SetName("Start Triple Toss-Up")
        self.start_triple_button.SetToolTip(
            "After Round 3 is solved, play the Triple Toss-Up: "
            "three quick toss-ups in a row, each $2,000. The "
            "winner of the third one starts Round 4."
        )
        self.start_triple_button.Bind(
            wx.EVT_BUTTON, self.on_start_triple)
        sizer.Add(self.start_triple_button, 0, wx.ALL, 8)
        self.start_triple_button.Disable()

        # --- Start Round 4, after the Triple Toss-Up ends ---
        self.start_round4_button = wx.Button(
            panel, label="Start &Round 4")
        self.start_round4_button.SetName("Start Round 4")
        self.start_round4_button.SetToolTip(
            "After the Triple Toss-Up ends, start Round 4 with "
            "the winner of the third Triple Toss-Up. Round 4 "
            "is the speed-up round: the host spins, then "
            "players guess letters."
        )
        self.start_round4_button.Bind(
            wx.EVT_BUTTON, self.on_start_round4)
        sizer.Add(self.start_round4_button, 0, wx.ALL, 8)
        self.start_round4_button.Disable()

        # --- Start Bonus Round, after Round 4 is solved ---
        self.start_bonus_button = wx.Button(
            panel, label="Start &Bonus Round")
        self.start_bonus_button.SetName("Start Bonus Round")
        self.start_bonus_button.SetToolTip(
            "After Round 4 is solved, start the Bonus Round "
            "with the player who has the most money. R, S, T, "
            "L, N and E are already on the board."
        )
        self.start_bonus_button.Bind(
            wx.EVT_BUTTON, self.on_start_bonus)
        sizer.Add(self.start_bonus_button, 0, wx.ALL, 8)
        self.start_bonus_button.Disable()

        # --- Bonus Round: pick letters, then solve in 10 seconds ---
        self.bonus_picks_button = wx.Button(
            panel, label="Bonus: &Pick 3 Consonants and 1 Vowel")
        self.bonus_picks_button.SetName("Bonus Pick Letters")
        self.bonus_picks_button.SetToolTip(
            "In the Bonus Round, pick 3 consonants and 1 vowel. "
            "R, S, T, L, N and E are already on the board."
        )
        self.bonus_picks_button.Bind(
            wx.EVT_BUTTON, self.on_bonus_picks)
        sizer.Add(self.bonus_picks_button, 0, wx.ALL, 8)
        self.bonus_picks_button.Disable()

        self.bonus_solve_button = wx.Button(
            panel, label="Bonus: &Solve in 10 Seconds")
        self.bonus_solve_button.SetName("Bonus Solve")
        self.bonus_solve_button.SetToolTip(
            "After picking your letters, solve the bonus phrase. "
            "You have 10 seconds. Solving wins $25,000."
        )
        self.bonus_solve_button.Bind(
            wx.EVT_BUTTON, self.on_bonus_solve)
        sizer.Add(self.bonus_solve_button, 0, wx.ALL, 8)
        self.bonus_solve_button.Disable()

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

    def _play_file_sound(self, filename, volume=None):
        """Play one file from Sounds/ on a mixer.Sound channel.

        Voice/music files play on Sound channels, so they can
        overlap the theme, which is on pygame.mixer.music.
        volume, when given, is set on the Sound before it
        plays (1.0 is full volume). The chant passes 1.0;
        other sounds leave it unset and play at pygame's
        default full volume.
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
                if volume is not None:
                    sound.set_volume(volume)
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
            if filename == CHANT_FILE:
                # Chant up loud, at full volume, so Ashley
                # can hear it before she plays.
                self._play_file_sound(filename, volume=CHANT_VOLUME)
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
        if getattr(self, "npc_box", None) is not None \
                and self.npc_box.GetValue():
            # NPC game: only Ashley's name is used; the
            # other three players are Christina, Clyde
            # McBride and Arnold, with their own voices.
            self.players_box.Disable()
            for i, ctrl in enumerate(self.name_ctrls):
                if i == 0:
                    ctrl.Enable()
                else:
                    ctrl.Disable()
            return
        self.players_box.Enable()
        count = self.players_box.GetSelection()
        for i, ctrl in enumerate(self.name_ctrls):
            if count is None or i <= count:
                ctrl.Enable()
            else:
                ctrl.Disable()

    def on_npc_changed(self, event):
        self._apply_name_enabling()
        event.Skip()

    def _set_setup_enabled(self, enabled):
        self.players_box.Enable(enabled)
        if getattr(self, "npc_box", None) is not None:
            self.npc_box.Enable(enabled)
        self.start_button.Enable(enabled)
        if enabled:
            self._apply_name_enabling()
        else:
            for ctrl in self.name_ctrls:
                ctrl.Disable()

    def _set_start_buttons_enabled(self, enabled):
        for b in (self.start_round2_button, self.start_round3_button,
                  self.start_triple_button, self.start_round4_button,
                  self.start_bonus_button):
            if enabled:
                b.Enable()
            else:
                b.Disable()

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
            self.start_round2_button.Disable()
            self.start_round3_button.Disable()
            self.start_triple_button.Disable()
            self.start_round4_button.Disable()
            self.start_bonus_button.Disable()
            self.bonus_picks_button.Disable()
            self.bonus_solve_button.Disable()
            self.save_button.Disable()
            return

        # Toss-up first: show the toss-up board, not the main
        # board, and only the toss-up buttons (plus Hear the
        # Board, in Pat's voice) are live. The label names
        # the toss-up and its prize, and shows its category,
        # so NVDA reads the category for every toss-up.
        if g.tossup_active:
            self.category_label.SetLabel(
                f"{g.tossup_label()}! Category: "
                + g.tossup_category)
            self.phrase_label.SetLabel(g.tossup_board())
            self.turn_label.SetLabel(
                f"{g.tossup_label()}! ${g.tossup_prize:,}. "
                "Reveal a letter, then buzz in when you know it.")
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
            self.start_round2_button.Disable()
            self.start_round3_button.Disable()
            self.start_triple_button.Disable()
            self.start_round4_button.Disable()
            self.start_bonus_button.Disable()
            self.bonus_picks_button.Disable()
            self.bonus_solve_button.Disable()
            self.save_button.Enable()
            # An NPC may buzz in on this toss-up once
            # enough letters are showing (see _run_npc_step).
            self._schedule_npc_turn()
            return

        self.hear_board_button.Enable()
        cur = g.players[g.current]
        c, v = g.hidden_counts()
        if g.bonus_active:
            self.category_label.SetLabel(
                "Bonus Round - Category: " + g.category)
        else:
            self.category_label.SetLabel(
                f"Round {g.round_number} - Category: " + g.category
                if g.round_number >= 1 else "Category: " + g.category)
        self.phrase_label.SetLabel(self.phrase_display())
        if g.bonus_active:
            self.turn_label.SetLabel(
                f"Bonus Round - Turn: {cur['name']}.  "
                f"Bank: ${cur['bank']}")
        else:
            self.turn_label.SetLabel(
                f"Round {g.round_number} - Turn: {cur['name']}.  "
                f"Bank: ${cur['bank']}"
                if g.round_number >= 1
                else f"Turn: {cur['name']}.  Bank: ${cur['bank']}")
        self.letters_label.SetLabel(
            f"Letters still hidden: {c + v} ({c} consonant, {v} vowel)")
        self.banks_label.SetLabel(
            "Banks: " + "   ".join(
                f"{p['name']}: ${p['bank']}" for p in g.players))

        self.new_game_button.Disable()
        self.start_round2_button.Disable()
        self.start_round3_button.Disable()
        self.start_triple_button.Disable()
        self.start_round4_button.Disable()
        self.start_bonus_button.Disable()
        self.bonus_picks_button.Disable()
        self.bonus_solve_button.Disable()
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
        elif st == "bonus":
            # Bonus Round: no spinning or buying. Pick the
            # letters first, then solve in 10 seconds.
            if g.bonus_ready_to_solve():
                self.bonus_solve_button.Enable()
            else:
                self.bonus_picks_button.Enable()
        elif st == "round_over":
            # A round is solved: no more spins or buys in
            # this round. The next step's Start button is
            # the way to play on: Round 1 -> Round 2,
            # Round 2 -> Round 3, Round 3 -> Triple
            # Toss-Up -> Round 4, Round 4 -> Bonus Round.
            if g.round_number == 1:
                self.start_round2_button.Enable()
            elif g.round_number == 2:
                self.start_round3_button.Enable()
            elif g.round_number == 3:
                if g.triple_done:
                    self.start_round4_button.Enable()
                else:
                    self.start_triple_button.Enable()
            elif g.round_number == 4:
                self.start_bonus_button.Enable()
            else:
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
            # A Mystery wedge guess is free, so the buy
            # buttons stay live even with a $0 bank while
            # a Mystery wedge is waiting. The same free-guess
            # rule applies for an Express wedge waiting, for
            # Express mode, and for the Round 4 speed-up
            # after the host spins.
            if g.mystery_pending or g.express_pending \
                    or g.express_active \
                    or (g.round_number == 4 and g.speedup_value > 0):
                if c > 0:
                    self.buy_c_button.Enable()
                if v > 0:
                    self.buy_v_button.Enable()
            else:
                if cur["bank"] >= 250 and c > 0:
                    self.buy_c_button.Enable()
                if cur["bank"] >= 100 and v > 0:
                    self.buy_v_button.Enable()
        # If the turn now belongs to an NPC, queue its turn.
        # _schedule_npc_turn does nothing for Ashley's turn.
        self._schedule_npc_turn()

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

    # ---------- NPC turns ----------
    # An NPC turn is driven one step at a time, about 1.5
    # seconds apart, so Ashley can hear each NPC in its
    # own voice and hear Pat read the board between steps.
    # npc_take_turn() does the logic; these methods say it
    # out loud, play the right sound, and queue the next
    # step until the turn passes back to Ashley.

    def _speak_npc(self, name, text):
        """Say a short NPC line in that NPC's Fish Audio voice.

        Falls back to the Windows voice when Fish Audio is
        not available (no key file, no internet, no sound),
        so the NPC is still heard, just not in its own
        voice. The feedback text always says the same thing
        for NVDA, so nothing is voice-only.
        """
        if not text:
            return
        started, _reason = speak_text_npc(
            text, name,
            on_failed=lambda r: wx.CallAfter(
                speak_text_windows, text))
        if not started:
            speak_text_windows(text)

    def _speak_vanna(self, text):
        """Say a short Vanna line in her Fish Audio voice.

        Vanna shows the letters on the board; she is not a
        contestant, so she never speaks as a player. Same
        fallback as _speak_npc: the Windows voice when Fish
        Audio is not available (no key file, no internet,
        no sound). The feedback text already says the same
        thing for NVDA, so nothing is voice-only.
        """
        if not text:
            return
        started, _reason = speak_text_vanna(
            text,
            on_failed=lambda r: wx.CallAfter(
                speak_text_windows, text))
        if not started:
            speak_text_windows(text)

    def _schedule_npc_turn(self):
        """Queue one NPC step, if it is an NPC's turn now."""
        if self._npc_scheduled or self.spinning:
            return
        g = self.game
        if not g.in_game() or g.game_over or g.round_over:
            return
        if not g.tossup_active and not g.is_npc(g.current):
            return
        self._npc_scheduled = True
        try:
            wx.CallLater(1500, self._run_npc_step)
        except Exception:
            self._npc_scheduled = False
            self._run_npc_step()

    def _run_npc_step(self):
        """Run one NPC step, narrate it, queue the next."""
        self._npc_scheduled = False
        g = self.game
        if not g.in_game() or g.game_over or self.spinning:
            return
        if g.tossup_active:
            # A toss-up has no current turn: any NPC can
            # buzz. Only run when an NPC should buzz; until
            # enough letters are revealed, wait for Ashley
            # to press Reveal Next Toss-Up Letter again.
            if not g.npc_tossup_should_buzz():
                return
            buzzer = None
            for i in range(len(g.players)):
                if g.is_npc(i) and i not in g.tossup_out:
                    buzzer = i
                    break
            if buzzer is None:
                return
            g.current = buzzer
        elif not g.is_npc(g.current):
            return
        result = g.npc_take_turn()
        self._narrate_npc_step(result)
        self.update_all()
        action = result.get("action")
        if action in ("spin", "buy", "mystery", "express"):
            # The NPC's turn is not over yet: another step.
            self._schedule_npc_turn()
        elif action == "bonus_picks":
            self._schedule_npc_turn()
        elif action == "buzz":
            if result.get("solved"):
                # _after_tossup starts the next toss-up or
                # round, and schedules an NPC there if needed.
                self._after_tossup()
            elif g.tossup_active:
                self._schedule_npc_turn()
        elif action == "solve" and result.get("solved"):
            # Round solved: the next round's Start button
            # is the way on, pressed by Ashley by hand.
            self._focus_next_start_button()
        elif action == "pass":
            # Turn is back with Ashley (or the next player).
            if g.in_game() and not g.is_npc(g.current) \
                    and not g.tossup_active and not g.round_over:
                self.spin_button.SetFocus()

    def _focus_next_start_button(self):
        """Focus the next round's Start button after a solve."""
        g = self.game
        button = {
            1: self.start_round2_button,
            2: self.start_round3_button,
            3: self.start_triple_button,
            4: self.start_bonus_button,
        }.get(g.round_number, self.new_game_button)
        try:
            button.SetFocus()
        except Exception:
            pass

    def _narrate_npc_step(self, result):
        """Say what one NPC step did, in that NPC's voice."""
        g = self.game
        name = result.get("name", "")
        action = result.get("action")
        if action == "spin":
            kind, value = result.get("kind"), result.get("value")
            spin_file = (SPIN_WHEEL_FILE2
                         if g.round_number == 2
                         else SPIN_WHEEL_FILE)
            if kind == "dollars":
                self._play_file_sound(spin_file)
                self.sound.play("cash")
                line = f"{name} spun ${value}!"
                self.append_feedback(
                    f"{line} {name} now has "
                    f"${g.players[result['player']]['bank']}.")
            elif kind in ("mystery", "express"):
                self.append_feedback(
                    f"{name} landed on a {kind} wedge! "
                    "Guessing a free letter next.")
                line = f"{name} landed on a {kind} wedge!"
            elif kind == "special":
                if not self._play_file_sound(BANKRUPT_FILE):
                    self.sound.play("bankrupt")
                self.append_feedback(
                    f"{value}! {name}'s bank is now $0. "
                    "The turn must pass.")
                line = f"Oh no, {name} got {value}!"
            else:
                return
            self._speak_npc(name, line)
        elif action == "buy":
            letter = result.get("letter", "")
            count = result.get("count", 0)
            bank = result.get("bank", 0)
            if count > 0:
                if not self._play_file_sound(BELL_FILE):
                    self.sound.play("ding")
                plural = "s" if count != 1 else ""
                line = f"{name} found {count} {letter}{plural}!"
                self.append_feedback(
                    f"{letter}: {count} {letter}{plural} revealed. "
                    f"{name} now has ${bank}.")
            else:
                if not self._play_file_sound(WRONG_FILE):
                    self.sound.play("boop")
                line = f"{name} tried {letter}, and it is not there."
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    f"the phrase. {name} has ${bank}.")
            self._speak_npc(name, line)
            if count > 0:
                # Vanna shows the letter on the board.
                self._speak_vanna(g.vanna_reveal_text(letter, count))
        elif action == "mystery":
            letter = result.get("letter", "")
            count = result.get("count", 0)
            res = result.get("result")
            if count > 0 and res:
                self.sound.play("cash")
                line = (f"{name} took ${res[1]} from the "
                        "Mystery wedge!")
                self.append_feedback(
                    f"Mystery wedge: {name} found {count} "
                    f"{letter} and took ${res[1]}! "
                    f"{name} now has "
                    f"${g.players[result['player']]['bank']}.")
            else:
                line = f"{name} tried {letter}, and it is not there."
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. The Mystery wedge is lost.")
            self._speak_npc(name, line)
            if count > 0:
                # Vanna shows the letter on the board.
                self._speak_vanna(g.vanna_reveal_text(letter, count))
        elif action == "express":
            letter = result.get("letter", "")
            count = result.get("count", 0)
            line = (f"{name} found {count} {letter} on the "
                    "Express wedge and is continuing normally."
                    if count > 0 else
                    f"{name} tried {letter}, and it is not there.")
            self.append_feedback(
                f"Express wedge: {name} guessed {letter}, "
                f"{count} revealed, continuing normally.")
            self._speak_npc(name, line)
            if count > 0:
                # Vanna shows the letter on the board.
                self._speak_vanna(g.vanna_reveal_text(letter, count))
        elif action == "solve":
            if result.get("solved"):
                self.sound.play("win")
                self._play_file_sound(END_CREDITS_FILE)
                winner = g.players[g.round_winner]
                line = f"{name} solved Round {g.round_number}!"
                self.append_feedback(
                    f"Round {g.round_number} SOLVED! "
                    f"{winner['name']} wins Round "
                    f"{g.round_number} with "
                    f"${winner['bank']}! "
                    f"The phrase was: {g.phrase}")
                self._speak_npc(name, line)
        elif action == "buzz":
            if result.get("solved"):
                self.sound.play("win")
                winner = g.players[result["player"]]
                line = (f"{name} solved the toss-up and wins "
                        f"${result.get('prize', 0):,}!")
                self.append_feedback(
                    f"{g.tossup_label()} solved! "
                    f"{winner['name']} wins "
                    f"${result.get('prize', 0):,} and now has "
                    f"${winner['bank']}. "
                    f"The toss-up was: {g.tossup_phrase}")
                self._speak_npc(name, line)
            else:
                line = f"{name} tried, and that is not it."
                self.append_feedback(
                    f"Sorry, that is not the toss-up. "
                    f"{name} is out of this toss-up.")
                self._speak_npc(name, line)
        elif action == "pass":
            self.sound.play("turn")
            nxt = g.players[g.current]["name"] \
                if g.in_game() else ""
            line = f"{name} passes the turn."
            self.append_feedback(
                f"{line} Now it is {nxt}'s turn.")
            self._speak_npc(name, line)
        elif action == "bonus_picks":
            cons = result.get("consonants") or []
            vowel = result.get("vowel")
            line = (f"{name} picked {', '.join(cons)} "
                    f"and {vowel} for the Bonus Round.")
            self.append_feedback(line)
            self._speak_npc(name, line)
        elif action == "bonus_solve":
            if result.get("solved"):
                self.sound.play("win")
                self._play_file_sound(END_CREDITS_FILE)
                winner = g.players[g.winner]
                line = f"{name} solved the Bonus Round!"
                self.append_feedback(
                    f"Bonus Round SOLVED! {winner['name']} wins "
                    f"the $25,000 bonus prize and now has "
                    f"${winner['bank']}! "
                    f"The phrase was: {g.phrase}")
                self._speak_npc(name, line)
                self.new_game_button.SetFocus()
            else:
                line = f"{name} did not solve the Bonus Round."
                self.append_feedback(
                    f"{line} The phrase was: {g.phrase}. "
                    "That is the end of the game. Press New Game "
                    "to play again, or Save Results.")
                self._speak_npc(name, line)
                self.new_game_button.SetFocus()

    # ---------- setup / game flow ----------

    def on_player_count_changed(self, event):
        self._apply_name_enabling()
        event.Skip()

    def on_start_game(self, event):
        self.spin_timer.Stop()
        self.spinning = False
        # NPC game (the default, box ticked): Ashley plus
        # Christina, Clyde McBride and Arnold, each in
        # their own voice. Unticked: human players only,
        # using the number of players and names above.
        if getattr(self, "npc_box", None) is not None \
                and self.npc_box.GetValue():
            human = self.name_ctrls[0].GetValue().strip() or "Ashley"
            self.game.start_game_with_npcs(human)
            self._set_setup_enabled(False)
            self.set_feedback(
                f"Toss-Up 1! {human} plays with three NPCs: "
                "Christina, Clyde McBride and Arnold, "
                "$1,000.\n"
                f"Category: {self.game.tossup_category}.\n"
                f"Board: {self.game.tossup_board()}\n"
                "Press Reveal Next Toss-Up Letter to show a "
                "letter, then Buzz In to Solve when you know "
                "it. The NPCs can buzz in too. Pat reads the "
                "board out loud automatically."
            )
            self.update_all()
            self._auto_read_board()
            self.tossup_reveal_button.SetFocus()
            self._schedule_npc_turn()
            return
        count = self.players_box.GetSelection()
        if count < 0:
            count = 2
        count += 1
        names = []
        for i, ctrl in enumerate(self.name_ctrls):
            value = ctrl.GetValue().strip()
            names.append(value if value else f"Player {i + 1}")
        names = names[:count]

        # Start Game starts Toss-Up 1 ($1,000), then Toss-Up 2
        # ($1,000). The Round 1 phrase is picked only after
        # Toss-Up 2 ends. Pat announces the category out
        # loud (see _auto_read_board) and it is shown here
        # for NVDA.
        self.game.start_game(names)
        self._set_setup_enabled(False)
        plural = "s" if count > 1 else ""
        self.set_feedback(
            f"Toss-Up 1! {count} player{plural}, $1,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def _start_tossup_2(self):
        """Start Toss-Up 2, after Toss-Up 1 ends."""
        self.game.start_tossup_2()
        self.set_feedback(
            f"Toss-Up 2! $1,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. The "
            "winner of Toss-Up 2 starts Round 1. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def _start_next_triple_tossup(self):
        """Start the next Triple Toss-Up, after one ends."""
        self.game.start_next_triple_tossup()
        label = self.game.tossup_label()
        self.set_feedback(
            f"{label}! $2,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def _finish_triple_tossup(self):
        """Finish the Triple Toss-Up, after the third one ends."""
        self.game.finish_triple_tossup()
        winners = [self.game.players[i]["name"]
                   for i in self.game.triple_winners]
        if winners:
            starter = winners[-1]
            who = (f"The winner of the third Triple Toss-Up, "
                   f"{starter}, starts Round 4.")
        else:
            who = ("Nobody solved a Triple Toss-Up, so the "
                   "Round 3 winner starts Round 4.")
        self.set_feedback(
            "Triple Toss-Up finished! "
            + (f"Winners: {', '.join(winners)}. " if winners else "")
            + who + " Press Start Round 4."
        )
        self.update_all()
        self.start_round4_button.SetFocus()

    def _after_tossup(self):
        """Move on after a toss-up ends, in show order.

        Toss-Up 1 -> Toss-Up 2 -> Round 1.
        Triple Toss-Up 1 -> 2 -> 3 -> Round 4.
        """
        g = self.game
        if g.tossup_kind == "opening" and g.tossup_number == 1:
            self._start_tossup_2()
        elif g.tossup_kind == "opening":
            self._start_main_after_tossup()
        elif g.tossup_kind == "triple" and g.triple_index < 2:
            self._start_next_triple_tossup()
        else:
            self._finish_triple_tossup()

    def _start_main_after_tossup(self):
        """Pick the Round 1 phrase and start Round 1."""
        self.game.start_main_phrase()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 1! Category: {self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()

    def _start_round2_after_round1(self):
        """Pick the Round 2 phrase and start Round 2."""
        self.game.start_round_2()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 2! Category: {self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. Round 2 spins "
            "play Wheel2, and there are two Mystery wedges "
            "on the wheel. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()

    def on_start_round2(self, event):
        """Start Round 2, only after Round 1 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 1 or not g.round_over:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_round2_after_round1()

    def _start_round3_after_round2(self):
        """Pick the Round 3 phrase and start Round 3."""
        self.game.start_round_3()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 3! Prize Puzzle round. Category: "
            f"{self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. Round 3 spins "
            "play the wheel, and there is an Express wedge "
            "on the wheel. The winner of this round also "
            "wins a prize. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()

    def on_start_round3(self, event):
        """Start Round 3, only after Round 2 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 2 or not g.round_over:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_round3_after_round2()

    def _start_triple_after_round3(self):
        """Start the Triple Toss-Up, after Round 3 is solved."""
        self.game.start_triple_tossup()
        self.set_feedback(
            "Triple Toss-Up 1 of 3! $2,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. The "
            "winner of the third Triple Toss-Up starts Round 4. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def on_start_triple(self, event):
        """Start the Triple Toss-Up, only after Round 3 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 3 or not g.round_over \
                or g.triple_done or g.tossup_active:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_triple_after_round3()

    def _start_round4_after_round3(self):
        """Pick the Round 4 phrase and start Round 4."""
        self.game.start_round_4()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 4! Speed-up round. Category: "
            f"{self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. The host spins, "
            "then players take turns guessing letters for "
            "free. Each correct letter is worth the host's "
            "spin value. "
            "You can: Spin the Wheel (the host spins), Solve "
            "the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()

    def on_start_round4(self, event):
        """Start Round 4, only after the Triple Toss-Up ends."""
        g = self.game
        if not g.in_game() or g.round_number != 3 or not g.round_over \
                or not g.triple_done:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_round4_after_round3()

    def _start_bonus_after_round4(self):
        """Pick the Bonus Round phrase and start it."""
        bonus_player = self.game.start_bonus_round()
        self._play_file_sound(PUZZLE_FILE)
        player = self.game.players[bonus_player]
        self.set_feedback(
            f"Bonus Round! {player['name']} has the most money, "
            f"${player['bank']}, and plays alone.\n"
            f"Category: {self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            "R, S, T, L, N and E are already on the board. "
            "Press Bonus: Pick 3 Consonants and 1 Vowel, then "
            "Bonus: Solve in 10 Seconds. Solving wins $25,000."
        )
        self.update_all()
        self._auto_read_board()
        self.bonus_picks_button.SetFocus()

    def on_start_bonus(self, event):
        """Start the Bonus Round, only after Round 4 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 4 or not g.round_over:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_bonus_after_round4()

    def on_bonus_picks(self, event):
        """Pick the Bonus Round letters: 3 consonants, 1 vowel."""
        g = self.game
        if not g.bonus_active or g.bonus_ready_to_solve():
            return
        player = g.players[g.current]
        # 3 consonants first, then 1 vowel, each with the
        # plain letter dialog. These picks are free, not
        # purchases, and the feedback says so.
        while len(g.bonus_consonants) < 3:
            letter = self._ask_letter("consonant")
            if letter is None:
                self.update_all()
                self.bonus_picks_button.SetFocus()
                return  # cancelled: picks so far are kept
            if letter in VOWELS:
                self.append_feedback(
                    f"{letter} is a vowel. Pick a consonant.")
                continue
            if letter in g.letters_on_board:
                self.append_feedback(
                    f"{letter} is already on the board. "
                    "Pick another consonant.")
                continue
            count = g.bonus_pick_consonant(letter)
            if count is None:
                self.append_feedback(
                    f"Sorry, {letter} cannot be picked. "
                    "Pick another consonant.")
                continue
            plural = "s" if count != 1 else ""
            self.append_feedback(
                f"Bonus consonant {letter}: {count} {letter}{plural} "
                "revealed. That pick was free.")
        while g.bonus_vowel is None:
            letter = self._ask_letter("vowel")
            if letter is None:
                self.update_all()
                self.bonus_picks_button.SetFocus()
                return  # cancelled: picks so far are kept
            if letter not in VOWELS:
                self.append_feedback(
                    f"{letter} is not a vowel. Pick a vowel.")
                continue
            if letter in g.letters_on_board:
                self.append_feedback(
                    f"{letter} is already on the board. "
                    "Pick another vowel.")
                continue
            count = g.bonus_pick_vowel(letter)
            if count is None:
                self.append_feedback(
                    f"Sorry, {letter} cannot be picked. "
                    "Pick another vowel.")
                continue
            plural = "s" if count != 1 else ""
            self.append_feedback(
                f"Bonus vowel {letter}: {count} {letter}{plural} "
                "revealed. That pick was free.")
        self.append_feedback(
            f"Bonus letters picked: "
            f"{', '.join(g.bonus_consonants)} and "
            f"{g.bonus_vowel}. Board: {self.phrase_display()} "
            "Press Bonus: Solve in 10 Seconds when you are ready."
        )
        self.update_all()
        self._auto_read_board()
        self.bonus_solve_button.SetFocus()

    def on_bonus_solve(self, event):
        """Solve the Bonus Round phrase in 10 seconds.

        The clock sound plays, then the Solve dialog opens.
        The time taken to type the solve is measured; over
        10 seconds, the Bonus Round is lost. A correct solve
        in time wins $25,000 and ends the game.
        """
        g = self.game
        if not g.bonus_active or not g.bonus_ready_to_solve():
            return
        self._play_file_sound(CLOCK1_FILE)
        self._play_file_sound(SOLVE_MUSIC_FILE)
        started = time.time()
        text = self._ask_phrase()
        elapsed = time.time() - started
        if text is None:
            return  # cancelled: the Bonus Round is still open
        if g.bonus_solve(text, elapsed_seconds=elapsed):
            self.sound.play("win")
            self._play_file_sound(END_CREDITS_FILE)
            winner = g.players[g.winner]
            self.append_feedback(
                f"Bonus Round SOLVED! {winner['name']} wins "
                f"the $25,000 bonus prize and now has "
                f"${winner['bank']}!\n"
                f"The phrase was: {g.phrase}\n"
                f"Category: {g.category}\n"
                "That is the end of the game. Press New Game "
                "to play again, or Save Results."
            )
        else:
            if not self._play_file_sound(WRONG_FILE):
                self.sound.play("boop")
            if elapsed > 10:
                reason = ("The 10 seconds ran out.")
            else:
                reason = ("Sorry, that is not the phrase.")
            self.append_feedback(
                f"{reason} The Bonus Round is over.\n"
                f"The phrase was: {g.phrase}\n"
                f"Category: {g.category}\n"
                "That is the end of the game. Press New Game "
                "to play again, or Save Results."
            )
        self.update_all()
        self.new_game_button.SetFocus()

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
            # Vanna shows the toss-up letter on the board.
            self._speak_vanna(g.vanna_tossup_text(letter))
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
        label = g.tossup_label()
        prize = g.tossup_prize
        if g.solve_tossup(text, buzzer):
            winner = g.players[buzzer]
            self.sound.play("win")
            self.append_feedback(
                f"{label} solved! {winner['name']} wins "
                f"${prize:,} and now has ${winner['bank']}. "
                f"The toss-up was: {g.tossup_phrase}")
            self._after_tossup()
        else:
            if g.tossup_active:
                self.append_feedback(
                    f"Sorry, that is not the {label.lower()}. "
                    f"{g.players[buzzer]['name']} is out of this "
                    "toss-up. Reveal another letter or buzz in.")
                self.update_all()
                self.tossup_reveal_button.SetFocus()
            else:
                self.append_feedback(
                    f"No one solved the {label.lower()}. "
                    f"It was: {g.tossup_phrase}.")
                self._after_tossup()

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
        # nothing to stop here. A spin plays only the
        # round's wheel sound: Wheel2.mp3 in Round 2,
        # wheel.mp3 in Round 1. If it starts, the generated
        # ticks are not needed on top of it; if it fails to
        # play, the ticks are the fallback so the spin is
        # still audible. Wheel2 has no WAV copy in Sounds/,
        # so it plays as an MP3 through mixer.Sound.
        spin_file = (SPIN_WHEEL_FILE2
                     if self.game.round_number == 2
                     else SPIN_WHEEL_FILE)
        self._spin_file_playing = self._play_file_sound(spin_file)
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
        if kind == "none":
            # Spin was refused (Round 1 over, turn must pass,
            # or toss-up running): nothing happened, no bank
            # change, no Bankrupt sound.
            self.spinning = False
            self.append_feedback("That spin did not count.")
            self.update_all()
            return
        player = self.game.players[self.game.current]
        if kind == "express":
            # Express wedge (Round 3): no money yet. The
            # next letter guess is free, and if it is in
            # the phrase the player chooses Express mode
            # ($1,000 per letter, no spinning) or normal play.
            self.append_feedback(
                "Express wedge! Buy a consonant or a vowel "
                "to guess a letter -- that guess is free. "
                "If the letter is in the phrase, you can "
                "play Express for $1,000 for each time it "
                "appears, without spinning, or continue "
                "normally. A wrong letter in Express mode "
                "is Bankrupt."
            )
            self.update_all()
            self._auto_read_board()
            self.buy_c_button.SetFocus()
            return
        if kind == "dollars" and self.game.round_number == 4:
            # Speed-up round: the host spun, no money yet.
            # The next letter guesses are free, each correct
            # letter worth this spin value.
            self.sound.play("cash")
            self.append_feedback(
                f"Host spun: ${value}! {player['name']}, guess "
                f"a letter -- that guess is free. Each correct "
                f"letter is worth ${value} for each time it "
                "appears. A wrong letter passes the turn."
            )
            self.update_all()
            self._auto_read_board()
            self.buy_c_button.SetFocus()
            return
        if kind == "mystery":
            # Mystery wedge (Round 2): no money yet. The
            # next letter guess is free, and if it is in
            # the phrase the player chooses Take or Turn.
            self.append_feedback(
                "Mystery wedge! Buy a consonant or a vowel "
                "to guess a letter -- that guess is free. "
                "If the letter is in the phrase, you can "
                "take $1,000 for each time it appears, or "
                "turn the wedge over to see what is "
                "underneath: $10,000, or Bankrupt."
            )
            self.update_all()
            self._auto_read_board()
            self.buy_c_button.SetFocus()
            return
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
            # Was a Mystery wedge waiting? The guess is
            # free then, and a correct letter opens the
            # Take / Turn choice (handled below). The same
            # free-guess rule applies for an Express wedge
            # waiting, for Express mode, and for the Round 4
            # speed-up after the host spins.
            was_mystery = g.mystery_pending is not None
            was_express = g.express_pending
            was_express_active = g.express_active
            was_speedup = (g.round_number == 4 and g.speedup_active
                           and g.speedup_value > 0)
            speedup_value = g.speedup_value
            count = g.buy_consonant(letter)
            if count is not None:
                # Vanna shows the letter on the board.
                self._speak_vanna(
                    g.vanna_reveal_text(letter, count))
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
            was_mystery = g.mystery_pending is not None
            was_express = g.express_pending
            was_express_active = g.express_active
            was_speedup = (g.round_number == 4 and g.speedup_active
                           and g.speedup_value > 0)
            speedup_value = g.speedup_value
            count = g.buy_vowel(letter)
            if count is not None:
                # Vanna shows the letter on the board.
                self._speak_vanna(
                    g.vanna_reveal_text(letter, count))
            cost = 100
            # Buy a vowel ($100, unchanged): soft bell, then the
            # cash-register cha-ching 1.6 seconds later.
            self._play_buy_vowel_sounds()
            focus_button = self.buy_v_button

        if count is None:
            # Round 1 is over, or not enough money: the buy
            # was refused in the game logic, bank unchanged.
            self.append_feedback(
                f"Sorry, you cannot buy {letter} right now. "
                f"{player['name']} has ${player['bank']}."
            )
            self.update_all()
            focus_button.SetFocus()
            return

        if was_mystery:
            # Mystery wedge guess: free, so no cost is
            # charged and no "you spent" message applies.
            if count == 0:
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. The Mystery wedge is lost, "
                    "and no money was spent. "
                    f"{player['name']} has ${player['bank']}."
                )
                self.update_all()
                self._auto_read_board()
                focus_button.SetFocus()
                return
            # Correct Mystery letter: ask Take or Turn.
            plural = "s" if count > 1 else ""
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                "Mystery wedge! Take $1,000 for each one, "
                "or turn the wedge over?"
            )
            dlg = wx.SingleChoiceDialog(
                self, "Mystery wedge! Take $1,000 for each "
                f"{letter}, or turn the wedge over?",
                "Mystery wedge",
                [f"Take ${1000 * count}",
                 "Turn the wedge over"])
            dlg.SetName("Mystery wedge choice")
            if dlg.ShowModal() != wx.ID_OK:
                dlg.Destroy()
                # No choice made: keep the wedge waiting.
                self.update_all()
                focus_button.SetFocus()
                return
            choice = dlg.GetSelection()
            dlg.Destroy()
            result = g.resolve_mystery(
                "take" if choice == 0 else "turn")
            if result is None:
                self.append_feedback(
                    "The Mystery wedge is gone now.")
            elif result[0] == "take":
                self.sound.play("cash")
                self.append_feedback(
                    f"Mystery wedge: you took ${result[1]}! "
                    f"{player['name']} now has "
                    f"${player['bank']}."
                )
            elif result[1] == 10000:
                self.sound.play("cash")
                self.append_feedback(
                    "Mystery wedge: $10,000 underneath! "
                    f"{player['name']} now has "
                    f"${player['bank']}."
                )
            else:
                if not self._play_file_sound(BANKRUPT_FILE):
                    self.sound.play("bankrupt")
                self.append_feedback(
                    "Mystery wedge: Bankrupt underneath! "
                    f"{player['name']}'s bank is now $0. "
                    "The turn must pass.\n"
                    "Press Give Up to pass to the next player."
                )
                self.pass_button.SetFocus()
                self.update_all()
                self._auto_read_board()
                return
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

        if was_express:
            # Express wedge guess: free, so no cost is
            # charged and no "you spent" message applies.
            if count == 0:
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. The Express wedge is lost, "
                    "and no money was spent. "
                    f"{player['name']} has ${player['bank']}."
                )
                self.update_all()
                self._auto_read_board()
                focus_button.SetFocus()
                return
            # Correct Express letter: ask Express or normal.
            plural = "s" if count > 1 else ""
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                "Express wedge! Play Express for $1,000 for "
                "each one, without spinning, or continue "
                "normally?"
            )
            dlg = wx.SingleChoiceDialog(
                self, "Express wedge! Play Express for $1,000 "
                f"for each {letter}, or continue normally?",
                "Express wedge",
                [f"Play Express: ${1000 * count}",
                 "Continue normally"])
            dlg.SetName("Express wedge choice")
            if dlg.ShowModal() != wx.ID_OK:
                dlg.Destroy()
                # No choice made: keep the wedge waiting.
                self.update_all()
                focus_button.SetFocus()
                return
            choice = dlg.GetSelection()
            dlg.Destroy()
            result = g.resolve_express(
                "express" if choice == 0 else "normal")
            if result is None:
                self.append_feedback(
                    "The Express wedge is gone now.")
            elif result[0] == "express":
                self.sound.play("cash")
                self.append_feedback(
                    f"Express: you won ${result[1]}! "
                    f"{player['name']} now has "
                    f"${player['bank']}. Express mode is on: "
                    "guess letters for $1,000 each, no spinning. "
                    "A wrong letter in Express mode is Bankrupt."
                )
            else:
                self.append_feedback(
                    "Continuing normally. "
                    f"{player['name']} has ${player['bank']}."
                )
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

        if was_speedup:
            # Speed-up guess: free. A correct letter already
            # added the host's spin value per letter in the
            # game logic; a wrong letter passes the turn.
            if count == 0:
                if not self._play_file_sound(WRONG_FILE):
                    self.sound.play("boop")
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. No money was spent. "
                    f"{player['name']} has ${player['bank']}. "
                    "The turn must pass.\n"
                    "Press Give Up to pass to the next player."
                )
                self.pass_button.SetFocus()
                self.update_all()
                self._auto_read_board()
                return
            plural = "s" if count > 1 else ""
            self.sound.play("cash")
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                f"Speed-up: ${speedup_value} for each one, "
                f"so {player['name']} now has "
                f"${player['bank']}."
            )
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

        if was_express_active:
            # A letter guessed while Express mode was already
            # on: the game logic already added $1,000 per
            # letter, or wiped the bank on a wrong letter.
            if count == 0:
                if not self._play_file_sound(BANKRUPT_FILE):
                    self.sound.play("bankrupt")
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. Express mode: that is Bankrupt! "
                    f"{player['name']}'s bank is now $0. "
                    "The turn must pass.\n"
                    "Press Give Up to pass to the next player."
                )
                self.pass_button.SetFocus()
                self.update_all()
                self._auto_read_board()
                return
            plural = "s" if count > 1 else ""
            self.sound.play("cash")
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                f"Express mode: $1,000 for each one, so "
                f"{player['name']} now has ${player['bank']}."
            )
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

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
        if g.state() in ("over", "round_over", "bonus"):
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
            # round ends cleanly here; the next round's Start
            # button is the way on.
            # The Next Scene Groove was removed at Ashley's
            # request, so End Credits plays now, directly.
            self._play_file_sound(END_CREDITS_FILE)
            winner = g.players[g.round_winner]
            round_no = g.round_number
            if round_no == 1:
                next_text = ("Round 1 is complete. Press Start "
                             "Round 2 to play Round 2, or New Game "
                             "to play again, or Save Results.")
                focus_button = self.start_round2_button
            elif round_no == 2:
                next_text = ("Round 2 is complete. Press Start "
                             "Round 3 to play Round 3, or New Game "
                             "to play again, or Save Results.")
                focus_button = self.start_round3_button
            elif round_no == 3:
                next_text = ("Round 3 is complete. "
                             f"{winner['name']} also wins the "
                             "Prize Puzzle prize! Press Start "
                             "Round 4 to play Round 4, or New Game "
                             "to play again, or Save Results.")
                focus_button = self.start_round4_button
            elif round_no == 4:
                next_text = ("Round 4 is complete. Press Start "
                             "Bonus Round to play the Bonus Round, "
                             "or New Game to play again, or Save "
                             "Results.")
                focus_button = self.start_bonus_button
            else:
                next_text = (f"Round {round_no} is complete. "
                             "Press New Game to play again, or "
                             "Save Results.")
                focus_button = self.new_game_button
            self.append_feedback(
                f"Round {round_no} SOLVED! {winner['name']} wins "
                f"Round {round_no} with ${winner['bank']}!\n"
                f"The phrase was: {g.phrase}\n"
                f"Category: {g.category}\n"
                + next_text
            )
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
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
        if g.state() in ("over", "round_over", "bonus") or self.spinning:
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
            if g.round_number == 4 and g.speedup_active:
                options = ("The host spins, then you can guess a "
                           "letter, Solve the Phrase, or Give Up.")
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
                    if g.bonus_won:
                        f.write("Bonus Round: won the $25,000 "
                                "bonus prize.\n")
                    if g.prize_won:
                        f.write("Round 3: won the Prize Puzzle "
                                "prize.\n")
                elif g.round_over:
                    winner = g.players[g.round_winner]
                    f.write(f"Result: {winner['name']} solved "
                            f"Round {g.round_number} "
                            f"and won Round {g.round_number} "
                            f"with ${winner['bank']}.\n")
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
