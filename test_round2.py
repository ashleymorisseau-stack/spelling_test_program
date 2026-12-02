#!/usr/bin/env python3
"""Headless logic tests for Round 2 of wheel_of_fortune.py.

No audio playback, no window, no network. wx and pygame are
stubbed out before import, so only the pure game logic
(WheelGame, WHEEL_SPACES_ROUND2, wheel_spaces_for_round)
is exercised. Run after test_round1.py.
"""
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
    ):
        setattr(wx, name, _Dummy)
    wx.Bell = lambda *a, **k: None
    wx.CallAfter = lambda *a, **k: None
    for name in (
        "DEFAULT_DIALOG_STYLE", "TE_PROCESS_ENTER", "TE_MULTILINE",
        "TE_READONLY", "TE_WORDWRAP", "RA_SPECIFY_ROWS",
        "ALIGN_CENTER_VERTICAL", "EXPAND", "LEFT", "RIGHT", "TOP",
        "BOTTOM", "ALL", "ID_OK", "ID_CANCEL", "OK", "CANCEL",
        "ICON_INFORMATION", "FONTFAMILY_TELETYPE", "FONTSTYLE_NORMAL",
        "FONTWEIGHT_BOLD", "EVT_TIMER", "EVT_BUTTON", "EVT_RADIOBOX",
        "EVT_TEXT_ENTER",
    ):
        setattr(wx, name, 0)
    return wx


sys.modules["wx"] = _make_wx_stub()
sys.modules["pygame"] = types.ModuleType("pygame")

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import wheel_of_fortune as wof  # noqa: E402

passed = 0


def check(name, cond):
    global passed
    assert cond, "FAIL: " + name
    passed += 1
    print("ok - " + name)


def _play_to_round2():
    """A game through the toss-up and Round 1, into Round 2.

    Returns the WheelGame, with Round 2 started and the
    Round 1 winner as the current player.
    """
    g = wof.WheelGame()
    g.start_game(["Ashley", "Player 2", "Player 3"])
    assert g.solve_tossup(g.tossup_phrase, 1)
    g.start_main_phrase()
    assert g.round_number == 1
    assert g.attempt_solve(g.phrase)
    assert g.round_over and g.round_winner == 1
    assert not g.game_over
    g.start_round_2()
    return g


def _force_spin(g, wedge):
    """Force the next spin to land on one wedge."""
    orig = wof.random.choice
    wof.random.choice = lambda seq: wedge
    try:
        return g.spin()
    finally:
        wof.random.choice = orig


def _first_letter(g):
    return next(ch for ch in g.phrase if ch != " ")


# 1. Round 2 wheel values: 24 wedges, mostly $500-$900, top $3,500.
dollars2 = [s for s in wof.WHEEL_SPACES_ROUND2 if isinstance(s, int)]
specials2 = [s for s in wof.WHEEL_SPACES_ROUND2 if isinstance(s, str)]
check("Round 2 wheel has 24 wedges",
      len(wof.WHEEL_SPACES_ROUND2) == 24)
check("Round 2 wheel has 20 dollar wedges", len(dollars2) == 20)
check("Round 2 wheel top value is $3,500", max(dollars2) == 3500)
check("Round 2 dollars are $500-$900 except the $3,500 top",
      all(500 <= d <= 900 or d == 3500 for d in dollars2))
check("Round 2 wheel has both Mystery wedges",
      "MYSTERY_10000" in specials2
      and "MYSTERY_BANKRUPT" in specials2)
check("Round 2 wheel has BANKRUPT and BANKRUPTCY",
      "BANKRUPT" in specials2 and "BANKRUPTCY" in specials2)
check("wheel_spaces_for_round(2) is the Round 2 wheel",
      wof.wheel_spaces_for_round(2) is wof.WHEEL_SPACES_ROUND2)
check("wheel_spaces_for_round(1) is the Round 1 wheel",
      wof.wheel_spaces_for_round(1) is wof.WHEEL_SPACES)

# Round 1 wheel is unchanged.
dollars1 = [s for s in wof.WHEEL_SPACES if isinstance(s, int)]
check("Round 1 wheel top is still $2,500", max(dollars1) == 2500)
check("Round 1 wheel has no Mystery wedges",
      not any(isinstance(s, str) and s.startswith("MYSTERY")
              for s in wof.WHEEL_SPACES))

# 2. Round 2 starts after Round 1, with the Round 1 winner.
g = _play_to_round2()
check("Round 2 starts after Round 1", g.round_number == 2)
check("Round 2 is not over at start", not g.round_over)
check("Round 1 winner starts Round 2", g.current == 1)
check("Round 2 phrase is set and fresh", bool(g.phrase))
check("Round 2 banks are kept from Round 1",
      g.round_start_banks == [0, 1000, 0])
check("Round 2 state is not_spun", g.state() == "not_spun")
check("no Mystery wedge waiting at Round 2 start",
      g.mystery_pending is None)

# 3. A normal Round 2 spin uses Round 2 values.
bank_before = g.players[1]["bank"]
kind, value = _force_spin(g, 700)
check("forced $700 spin returns dollars", (kind, value) == ("dollars", 700))
check("Round 2 spin adds the wedge value",
      g.players[1]["bank"] == bank_before + 700)

# 4. Mystery wedge: $10,000, take $1,000 per letter.
g2 = _play_to_round2()
g2.players[1]["bank"] = 0  # Mystery guess must work with a $0 bank.
kind, value = _force_spin(g2, "MYSTERY_10000")
check("Mystery spin returns mystery kind",
      (kind, value) == ("mystery", "MYSTERY_10000"))
check("Mystery spin changes no money yet",
      g2.players[1]["bank"] == 0)
check("Mystery wedge is waiting", g2.mystery_pending == "MYSTERY_10000")
check("spin refused while Mystery is waiting",
      g2.spin() == ("none", 0))
letter = _first_letter(g2)
count = g2.buy_consonant(letter) if letter not in wof.VOWELS \
    else g2.buy_vowel(letter)
check("Mystery letter guess reveals at least one", count >= 1)
check("Mystery guess is free (bank still $0)",
      g2.players[1]["bank"] == 0)
check("Mystery letter count is recorded",
      g2.mystery_letter_count == count)
result = g2.resolve_mystery("take")
check("Mystery take returns the amount",
      result == ("take", 1000 * count))
check("Mystery take adds $1,000 per letter",
      g2.players[1]["bank"] == 1000 * count)
check("Mystery wedge is cleared after take",
      g2.mystery_pending is None)
check("Mystery cannot be resolved twice",
      g2.resolve_mystery("take") is None)

# 5. Mystery wedge: $10,000, turn it over.
g3 = _play_to_round2()
g3.players[1]["bank"] = 500
_force_spin(g3, "MYSTERY_10000")
letter = _first_letter(g3)
count = g3.buy_consonant(letter) if letter not in wof.VOWELS \
    else g3.buy_vowel(letter)
assert count >= 1
result = g3.resolve_mystery("turn")
check("Mystery turn over $10,000 returns it",
      result == ("turn", 10000))
check("Mystery turn adds $10,000",
      g3.players[1]["bank"] == 10500)
check("Mystery turn does not pass the turn", not g3.must_pass)

# 6. Mystery wedge: Bankrupt underneath, turn it over.
g4 = _play_to_round2()
g4.players[1]["bank"] = 2000
_force_spin(g4, "MYSTERY_BANKRUPT")
letter = _first_letter(g4)
count = g4.buy_consonant(letter) if letter not in wof.VOWELS \
    else g4.buy_vowel(letter)
assert count >= 1
result = g4.resolve_mystery("turn")
check("Mystery turn over Bankrupt returns it",
      result == ("turn", "BANKRUPT"))
check("Mystery Bankrupt wipes the bank",
      g4.players[1]["bank"] == 0)
check("Mystery Bankrupt forces a pass", g4.must_pass)

# 7. Mystery wedge: wrong letter loses the wedge, free, no pass.
g5 = _play_to_round2()
g5.players[1]["bank"] = 300
_force_spin(g5, "MYSTERY_10000")
absent = next(ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
              if ch not in g5.phrase and ch not in wof.VOWELS)
count = g5.buy_consonant(absent)
check("wrong Mystery letter reveals none", count == 0)
check("wrong Mystery letter clears the wedge",
      g5.mystery_pending is None)
check("wrong Mystery letter costs nothing",
      g5.players[1]["bank"] == 300)
check("wrong Mystery letter does not pass the turn",
      not g5.must_pass)
check("Mystery cannot be resolved after a wrong letter",
      g5.resolve_mystery("take") is None)

# 8. Normal Round 2 buys still charge and refuse when broke.
g6 = _play_to_round2()
g6.players[1]["bank"] = 50
check("Round 2 buy consonant refused under $250",
      g6.buy_consonant("T") is None)
check("Round 2 buy vowel refused under $100",
      g6.buy_vowel("A") is None)
g6.players[1]["bank"] = 1000
letter = _first_letter(g6)
before = g6.players[1]["bank"]
if letter in wof.VOWELS:
    assert g6.buy_vowel(letter) >= 1
    check("Round 2 buy vowel charges $100",
          g6.players[1]["bank"] == before - 100)
else:
    assert g6.buy_consonant(letter) >= 1
    check("Round 2 buy consonant charges $250",
          g6.players[1]["bank"] == before - 250)

# 9. Solving ends Round 2 only, not the whole game.
g7 = _play_to_round2()
assert g7.attempt_solve(g7.phrase)
check("solving sets Round 2 round_over", g7.round_over)
check("solving sets Round 2 round_winner",
      g7.round_winner == g7.current)
check("solving Round 2 does NOT set game_over", not g7.game_over)
check("state after Round 2 solve is round_over",
      g7.state() == "round_over")
check("Round 2 number is still 2", g7.round_number == 2)
bank_after = g7.players[g7.current]["bank"]
check("spin refused after Round 2", g7.spin() == ("none", 0))
check("buy refused after Round 2",
      g7.buy_consonant("Z") is None)
check("solve refused after Round 2",
      not g7.attempt_solve(g7.phrase))
check("bank unchanged after Round 2",
      g7.players[g7.current]["bank"] == bank_after)

# 10. Round 1 still works end to end (regression).
g8 = wof.WheelGame()
g8.start_game(["Ashley", "Player 2", "Player 3"])
assert g8.solve_tossup(g8.tossup_phrase, 0)
g8.start_main_phrase()
check("regression: Round 1 still starts", g8.round_number == 1)
kind, value = g8.spin()
check("regression: Round 1 spin is dollars or special",
      kind in ("dollars", "special"))
assert g8.attempt_solve(g8.phrase)
check("regression: Round 1 solve ends Round 1 only",
      g8.round_over and not g8.game_over)

print(f"\n{passed} Round 2 logic tests passed.")
