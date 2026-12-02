#!/usr/bin/env python3
"""Headless logic tests for the NPC competitors in
wheel_of_fortune.py: Christina, Clyde McBride and Arnold.

No audio playback, no window, no network. wx and pygame are
stubbed out before import, so only the pure game logic
(WheelGame, NPC_VOICES, speak_text_npc, _fish_audio_tts_bytes)
is exercised. Fish Audio calls use a fake opener, so no real
request is ever made.
Run after test_round1.py - test_tossups.py.
"""
import json
import os
import random
import sys
import types


def _make_wx_stub():
    wx = types.ModuleType("wx")

    class _Dummy:
        def __init__(self, *a, **k):
            pass

        def __getattr__(self, name):
            return _Dummy()

        def __call__(self, *a, **k):
            return _Dummy()

    class _WxMeta(type):
        def __getattr__(cls, name):
            return _Dummy

    class _Wx(metaclass=_WxMeta):
        pass

    for name in (
        "App", "Frame", "Dialog", "Panel", "BoxSizer", "StaticText",
        "TextCtrl", "Button", "RadioBox", "Timer", "Font",
        "SingleChoiceDialog", "MessageBox", "CallLater",
        "CheckBox",
    ):
        setattr(wx, name, _Dummy)
    wx.Bell = lambda *a, **k: None
    wx.CallAfter = lambda *a, **k: None
    wx.CallLater = lambda *a, **k: None
    for name in (
        "DEFAULT_DIALOG_STYLE", "TE_PROCESS_ENTER", "TE_MULTILINE",
        "TE_READONLY", "TE_WORDWRAP", "RA_SPECIFY_ROWS",
        "ALIGN_CENTER_VERTICAL", "EXPAND", "LEFT", "RIGHT", "TOP",
        "BOTTOM", "ALL", "ID_OK", "ID_CANCEL", "OK", "CANCEL",
        "ICON_INFORMATION", "FONTFAMILY_TELETYPE", "FONTSTYLE_NORMAL",
        "FONTWEIGHT_BOLD", "EVT_TIMER", "EVT_BUTTON", "EVT_RADIOBOX",
        "EVT_CHECKBOX", "EVT_TEXT_ENTER",
    ):
        setattr(wx, name, 0)
    return wx


sys.modules["wx"] = _make_wx_stub()
sys.modules["pygame"] = types.ModuleType("pygame")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import wheel_of_fortune as wof  # noqa: E402

random.seed(0)
passed = 0


def check(name, cond):
    global passed
    assert cond, "FAIL: " + name
    passed += 1
    print("ok - " + name)


def _start_npc_game():
    """Ashley plus the three NPCs, in Toss-Up 1."""
    g = wof.WheelGame()
    g.start_game_with_npcs("Ashley")
    return g


def _play_to_round1(g, tossup_winner=0):
    """Finish both opening toss-ups, start Round 1."""
    assert g.solve_tossup(g.tossup_phrase, tossup_winner)
    g.start_tossup_2()
    assert g.solve_tossup(g.tossup_phrase, tossup_winner)
    g.start_main_phrase()
    return g


# 1. Voice ids: the three NPCs, Pat, and the announcer.
check("Christina voice id is the approved one",
      wof.NPC_VOICES["Christina"]
      == "03f3d46500014d31b9c87eea2bbe460e")
check("Clyde McBride voice id is the approved one",
      wof.NPC_VOICES["Clyde McBride"]
      == "4e3d811cbecb43d2ad5efc90cd20102c")
check("Arnold voice id is the approved one",
      wof.NPC_VOICES["Arnold"]
      == "d78b1d40b8a04394b292588cefd760ac")
check("there are exactly three NPC voices",
      len(wof.NPC_VOICES) == 3)
check("Pat voice id is unchanged",
      wof.PAT_REFERENCE_ID_FALLBACK
      == "b5d8000d37ef4e6aa64306f4152379b5")
check("announcer voice id is Charlie Sheen",
      wof.ANNOUNCER_REFERENCE_ID
      == "d7ebcc271a2242bdb63a18a6bd6aa83f")

# 2. The announcer is untouched: same file, same intro step.
check("announcer file is Announcer Opening.mp3",
      wof.ANNOUNCER_FILE == "Announcer Opening.mp3")
check("intro still has chant, theme, clapping, announcer, Pat",
      [f for _d, f in wof.INTRO_STEPS] == [
          wof.CHANT_FILE, wof.THEME_SONG_FILE, wof.CLAPPING_FILE,
          wof.ANNOUNCER_FILE, wof.HOST_FILE])
check("announcer still plays 2 seconds after clapping, "
      "8 seconds into the intro",
      wof.INTRO_STEPS[3] == (2000, wof.ANNOUNCER_FILE))
check("Pat welcome is still last in the intro",
      wof.INTRO_STEPS[-1][1] == wof.HOST_FILE)

# 3. start_game_with_npcs: Ashley human, three NPCs, separate banks.
g = _start_npc_game()
check("NPC game has four players",
      len(g.players) == 4)
check("player 1 is Ashley, the human player",
      g.players[0]["name"] == "Ashley"
      and not g.is_npc(0))
check("player 2 is Christina, an NPC",
      g.players[1]["name"] == "Christina" and g.is_npc(1))
check("player 3 is Clyde McBride, an NPC",
      g.players[2]["name"] == "Clyde McBride" and g.is_npc(2))
check("player 4 is Arnold, an NPC",
      g.players[3]["name"] == "Arnold" and g.is_npc(3))
check("each NPC carries its own voice id",
      g.npc_voice_id(1) == wof.NPC_VOICES["Christina"]
      and g.npc_voice_id(2) == wof.NPC_VOICES["Clyde McBride"]
      and g.npc_voice_id(3) == wof.NPC_VOICES["Arnold"])
check("Ashley has no NPC voice id",
      g.npc_voice_id(0) is None)
check("NPC game starts in Toss-Up 1",
      g.tossup_active and g.tossup_number == 1)
check("all four banks start at $0, separate",
      [p["bank"] for p in g.players] == [0, 0, 0, 0])

# 4. A human-only game is unchanged: no NPCs, no voice ids.
g2 = wof.WheelGame()
g2.start_game(["Ashley", "Player 2", "Player 3"])
check("human-only game has no NPCs",
      not any(g2.is_npc(i) for i in range(3)))
check("human-only players have no voice ids",
      all(g2.npc_voice_id(i) is None for i in range(3)))
check("human-only game still starts in Toss-Up 1",
      g2.tossup_active)

# 5. NPC letter guessing: frequency order, never repeats a
# letter, never guesses a letter already on the board.
g3 = _start_npc_game()
_play_to_round1(g3)
g3.current = 1  # Christina's turn
first = g3.npc_next_letter()
check("NPC first guess is a common letter",
      first in "ETAOINSHRDLU")
check("NPC does not guess a letter already on the board",
      first not in g3.letters_on_board)
seen = []
for _ in range(5):
    letter = g3.npc_next_letter()
    assert letter is not None
    check("NPC never guesses the same letter twice",
          letter not in seen)
    seen.append(letter)
    # Pretend the guess was made, right or wrong.
    g3.guessed_letters.add(letter)
check("NPC guesses five different letters in a row",
      len(set(seen)) == 5)

# 6. NPC solve rule: only when 2 or fewer letters are hidden.
g4 = _start_npc_game()
_play_to_round1(g4)
check("NPC does not solve a fresh phrase",
      not g4.npc_should_solve())
# Reveal all but two letters of the phrase.
hidden = [i for i, ch in enumerate(g4.phrase)
          if ch != " " and not g4.positions_revealed[i]]
for i in hidden[:-2]:
    g4.positions_revealed[i] = True
    g4.letters_on_board.add(g4.phrase[i])
check("NPC solves when only two letters are hidden",
      g4.npc_should_solve())

# 7. NPC toss-up buzz: waits until enough is showing, then buzzes.
g5 = _start_npc_game()
check("NPC does not buzz with no toss-up letters showing",
      not g5.npc_tossup_should_buzz())
while not g5.npc_tossup_should_buzz():
    assert g5.reveal_next_tossup_letter() is not None
check("NPC buzzes once half the toss-up is showing",
      g5.npc_tossup_should_buzz())
g5.current = 2  # Clyde McBride buzzes in
result = g5.npc_take_turn()
check("NPC buzz-in solves the toss-up",
      result["action"] == "buzz" and result["solved"])
check("NPC toss-up winner is Clyde McBride",
      g5.tossup_winner == 2)
check("NPC toss-up winner gets $1,000",
      g5.players[2]["bank"] == 1000)
check("Ashley's bank is untouched by the NPC toss-up win",
      g5.players[0]["bank"] == 0)

# 8. A wrong buzz locks that NPC out of that toss-up only,
# and npc_take_turn then says locked_out.
g6 = _start_npc_game()
assert not g6.solve_tossup("WRONG GUESS", 1)
check("wrong NPC buzzer is locked out of this toss-up",
      1 in g6.tossup_out)
g6.current = 1
result = g6.npc_take_turn()
check("locked-out NPC does not buzz again",
      result["action"] == "locked_out")
check("toss-up is still running for the others",
      g6.tossup_active)
# The lockout does not carry into Toss-Up 2.
g6.start_tossup_2()
check("NPC lockout does not carry into Toss-Up 2",
      1 not in g6.tossup_out)

# 9. NPC round turn: spin, buy, solve -- banks stay separate.
g7 = _start_npc_game()
_play_to_round1(g7)
# Reveal all but two letters, so the NPC solves on its turn.
hidden = [i for i, ch in enumerate(g7.phrase)
          if ch != " " and not g7.positions_revealed[i]]
for i in hidden[:-2]:
    g7.positions_revealed[i] = True
    g7.letters_on_board.add(g7.phrase[i])
g7.current = 3  # Arnold's turn
ashley_bank_before = g7.players[0]["bank"]
result = g7.npc_take_turn()
check("NPC solves a nearly finished round",
      result["action"] == "solve" and result["solved"])
check("NPC is the round winner",
      g7.round_winner == 3)
check("round ends cleanly after an NPC solve",
      g7.round_over and not g7.game_over)
check("NPC round win does not touch Ashley's bank",
      g7.players[0]["bank"] == ashley_bank_before)

# 10. NPC takes a full turn without crashing: spin and buy,
# guessed letters never repeat, Ashley's bank never moves.
g8 = _start_npc_game()
_play_to_round1(g8)
g8.current = 1
g8.players[1]["bank"] = 1000
ashley_bank = g8.players[0]["bank"]
guessed = []
steps = 0
while steps < 40:
    steps += 1
    result = g8.npc_take_turn()
    if result["action"] == "buy":
        check("NPC never guesses the same letter twice in a turn",
              result["letter"] not in guessed)
        guessed.append(result["letter"])
    if result["action"] in ("pass", "solve"):
        break
    if g8.round_over or g8.game_over:
        break
    if not g8.is_npc(g8.current):
        break
check("NPC turn finishes in a bounded number of steps",
      steps < 40)
check("NPC turn leaves Ashley's bank alone",
      g8.players[0]["bank"] == ashley_bank)
check("NPC turn leaves the other NPCs' banks alone",
      g8.players[2]["bank"] == 0 and g8.players[3]["bank"] == 0)

# 11. An NPC turn is not run for Ashley.
g9 = _start_npc_game()
_play_to_round1(g9)
g9.current = 0
result = g9.npc_take_turn()
check("npc_take_turn refuses Ashley's turn",
      result["action"] == "not_npc")

# 12. Mystery wedge: an NPC guesses free and takes the safe money.
g10 = _start_npc_game()
_play_to_round1(g10)
g10.start_round_2()
g10.current = 1
g10.players[1]["bank"] = 500
# Force a Mystery wedge, with E in the phrase if possible.
g10.mystery_pending = "MYSTERY_10000"
g10.spun = True
before = g10.players[1]["bank"]
result = g10.npc_take_turn()
check("NPC settles a Mystery wedge",
      result["action"] == "mystery")
check("NPC takes the safe Mystery money, never turns it over",
      result.get("result") is None
      or result["result"][0] == "take")
check("Mystery wedge is cleared after the NPC guess",
      g10.mystery_pending is None)
check("NPC bank does not go below $0 on a Mystery wedge",
      g10.players[1]["bank"] >= 0)

# 13. Express wedge: an NPC guesses free and continues normally.
g11 = _start_npc_game()
_play_to_round1(g11)
g11.start_round_2()
assert g11.attempt_solve(g11.phrase)
g11.start_round_3()
g11.current = 2
g11.players[2]["bank"] = 500
g11.express_pending = True
g11.spun = True
result = g11.npc_take_turn()
check("NPC settles an Express wedge",
      result["action"] == "express")
check("NPC continues normally on Express, never risks Express mode",
      result.get("result") is None
      or result["result"][0] == "normal")
check("Express wedge is cleared after the NPC guess",
      not g11.express_pending)
check("Express mode is not on after an NPC Express guess",
      not g11.express_active)

# 14. Bonus Round: an NPC who is richest plays alone, picks
# letters and solves when the board is nearly full.
g12 = _start_npc_game()
_play_to_round1(g12)
assert g12.attempt_solve(g12.phrase)
g12.start_round_2()
assert g12.attempt_solve(g12.phrase)
g12.start_round_3()
assert g12.attempt_solve(g12.phrase)
g12.start_triple_tossup()
for winner in (0, 1, 2):
    assert g12.solve_tossup(g12.tossup_phrase, winner)
    if winner < 2:
        assert g12.start_next_triple_tossup()
assert not g12.start_next_triple_tossup()
g12.start_round_4()
assert g12.attempt_solve(g12.phrase)
# Make Christina the richest, so the Bonus Round is hers alone.
g12.players[1]["bank"] = 9000
g12.players[0]["bank"] = 1000
g12.players[2]["bank"] = 2000
g12.players[3]["bank"] = 3000
bonus_player = g12.start_bonus_round()
check("richest NPC starts the Bonus Round alone",
      bonus_player == 1)
# Reveal all but two letters of the bonus phrase.
hidden = [i for i, ch in enumerate(g12.phrase)
          if ch != " " and not g12.positions_revealed[i]]
for i in hidden[:-2]:
    g12.positions_revealed[i] = True
    g12.letters_on_board.add(g12.phrase[i])
steps = 0
while steps < 5:
    steps += 1
    result = g12.npc_take_turn()
    if result["action"] == "bonus_solve":
        break
check("NPC picks Bonus letters, then solves",
      result["action"] == "bonus_solve" and result["solved"])
check("NPC Bonus win is $25,000",
      g12.bonus_won and g12.players[1]["bank"] == 9000 + 25000)
check("Bonus Round ends the game after an NPC win",
      g12.game_over)

# 15. NPC voices go through Fish Audio with the right voice id.
class _FakeResponse:
    status = 200

    def __init__(self, body):
        self.body = body
        self.headers = None

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _FakeOpener:
    def __init__(self):
        self.requests = []

    def open(self, request, timeout=None):
        self.requests.append(request)
        return _FakeResponse(b"fake-mp3-bytes")


fake = _FakeOpener()
audio = wof._fish_audio_tts_bytes(
    "Hi, I am Christina!", "test-key-not-real",
    wof.NPC_VOICES["Christina"], _opener=fake)
check("Fish Audio returns the NPC audio bytes",
      audio == b"fake-mp3-bytes")
sent = json.loads(fake.requests[0].data.decode("utf-8"))
check("Fish Audio request uses Christina's voice id",
      sent["reference_id"] == wof.NPC_VOICES["Christina"])
check("Fish Audio request is English, mp3",
      sent["language"] == "en" and sent["format"] == "mp3")
check("Fish Audio request never carries the key in its body",
      "test-key-not-real" not in json.dumps(sent))

# 16. speak_text_npc: unknown NPC is refused, and a known NPC
# without a key file is refused with a plain reason, not a crash.
os.environ.pop("FISH_AUDIO_API_KEY", None)
started, reason = wof.speak_text_npc("Hello", "Nobody")
check("unknown NPC voice is refused",
      not started and "no voice" in reason.lower())
started, reason = wof.speak_text_npc("Hello", "Christina")
check("NPC voice without a key file is refused, not a crash",
      not started and "key" in reason.lower())

print(f"\n{passed} NPC logic tests passed.")
