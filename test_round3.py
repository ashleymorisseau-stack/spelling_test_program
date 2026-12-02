#!/usr/bin/env python3
"""Headless logic tests for Round 3 of wheel_of_fortune.py.

No audio playback, no window, no network. wx and pygame are
stubbed out before import, so only the pure game logic
(WheelGame, WHEEL_SPACES_ROUND3, wheel_spaces_for_round)
is exercised. Run after test_round1.py and test_round2.py.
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


def _play_to_round3():
    """A game through the toss-up, Round 1 and Round 2, into Round 3."""
    g = wof.WheelGame()
    g.start_game(["Ashley", "Player 2", "Player 3"])
    assert g.solve_tossup(g.tossup_phrase, 1)
    g.start_main_phrase()
    assert g.round_number == 1
    assert g.attempt_solve(g.phrase)
    g.start_round_2()
    assert g.round_number == 2
    assert g.attempt_solve(g.phrase)
    g.start_round_3()
    return g


def _force_spin(g, wedge):
    orig = wof.random.choice
    wof.random.choice = lambda seq: wedge
    try:
        return g.spin()
    finally:
        wof.random.choice = orig


def _first_letter(g):
    return next(ch for ch in g.phrase if ch != " ")


def _buy(g, letter):
    if letter in wof.VOWELS:
        return g.buy_vowel(letter)
    return g.buy_consonant(letter)


def _absent_consonant(g):
    return next(ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                if ch not in g.phrase and ch not in wof.VOWELS)


# 1. Round 3 wheel values.
dollars3 = [s for s in wof.WHEEL_SPACES_ROUND3 if isinstance(s, int)]
specials3 = [s for s in wof.WHEEL_SPACES_ROUND3 if isinstance(s, str)]
check("Round 3 wheel has 24 wedges",
      len(wof.WHEEL_SPACES_ROUND3) == 24)
check("Round 3 wheel has 21 dollar wedges", len(dollars3) == 21)
check("Round 3 wheel top value is $3,500", max(dollars3) == 3500)
check("Round 3 dollars are $500-$900 except the $3,500 top",
      all(500 <= d <= 900 or d == 3500 for d in dollars3))
check("Round 3 wheel has the Express wedge",
      "EXPRESS" in specials3)
check("Round 3 wheel has BANKRUPT and BANKRUPTCY",
      "BANKRUPT" in specials3 and "BANKRUPTCY" in specials3)
check("Round 3 wheel has no Mystery wedges",
      not any(s.startswith("MYSTERY") for s in specials3))
check("wheel_spaces_for_round(3) is the Round 3 wheel",
      wof.wheel_spaces_for_round(3) is wof.WHEEL_SPACES_ROUND3)
check("wheel_spaces_for_round(1) is still the Round 1 wheel",
      wof.wheel_spaces_for_round(1) is wof.WHEEL_SPACES)
check("wheel_spaces_for_round(2) is still the Round 2 wheel",
      wof.wheel_spaces_for_round(2) is wof.WHEEL_SPACES_ROUND2)

# 2. Round 3 starts after Round 2, with the Round 2 winner.
g = _play_to_round3()
check("Round 3 starts after Round 2", g.round_number == 3)
check("Round 3 is not over at start", not g.round_over)
check("Round 2 winner starts Round 3", g.current == 1)
check("Round 3 phrase is set and fresh", bool(g.phrase))
check("Round 3 banks are kept from Round 2",
      g.round_start_banks == [0, 1000, 0])
check("Round 3 state is not_spun", g.state() == "not_spun")
check("no Express wedge waiting at Round 3 start",
      not g.express_pending and not g.express_active)
check("no prize won at Round 3 start", not g.prize_won)

# 3. A normal Round 3 spin uses Round 3 values.
bank_before = g.players[1]["bank"]
kind, value = _force_spin(g, 700)
check("forced $700 spin returns dollars", (kind, value) == ("dollars", 700))
check("Round 3 spin adds the wedge value",
      g.players[1]["bank"] == bank_before + 700)

# 4. Express wedge: land, guess a letter, play Express.
g2 = _play_to_round3()
g2.players[1]["bank"] = 0
kind, value = _force_spin(g2, "EXPRESS")
check("Express spin returns express kind",
      (kind, value) == ("express", "EXPRESS"))
check("Express spin changes no money yet",
      g2.players[1]["bank"] == 0)
check("Express wedge is waiting", g2.express_pending)
check("spin refused while Express is waiting",
      g2.spin() == ("none", 0))
letter = _first_letter(g2)
count = _buy(g2, letter)
check("Express letter guess reveals at least one", count >= 1)
check("Express guess is free (bank still $0)",
      g2.players[1]["bank"] == 0)
check("Express letter count is recorded",
      g2.express_letter_count == count)
result = g2.resolve_express("express")
check("Express choice returns the amount",
      result == ("express", 1000 * count))
check("Express adds $1,000 per letter",
      g2.players[1]["bank"] == 1000 * count)
check("Express mode is on after choosing Express",
      g2.express_active)
check("Express wedge is cleared after choosing",
      not g2.express_pending)
check("Express cannot be resolved twice",
      g2.resolve_express("express") is None)

# 5. Express mode: another correct letter is $1,000 per letter.
other = next(ch for ch in g2.phrase
             if ch != " " and ch != letter
             and ch not in g2.letters_on_board)
before = g2.players[1]["bank"]
count2 = _buy(g2, other)
check("Express mode letter reveals at least one", count2 >= 1)
check("Express mode adds $1,000 per letter",
      g2.players[1]["bank"] == before + 1000 * count2)

# 6. Express mode: a wrong letter is Bankrupt.
g3 = _play_to_round3()
g3.players[1]["bank"] = 2000
_force_spin(g3, "EXPRESS")
letter = _first_letter(g3)
assert _buy(g3, letter) >= 1
assert g3.resolve_express("express") is not None
absent = _absent_consonant(g3)
count = g3.buy_consonant(absent)
check("wrong Express letter reveals none", count == 0)
check("wrong Express letter wipes the bank",
      g3.players[1]["bank"] == 0)
check("wrong Express letter forces a pass", g3.must_pass)
check("Express mode is off after a wrong letter",
      not g3.express_active)

# 7. Express wedge: choose to continue normally instead.
g4 = _play_to_round3()
g4.players[1]["bank"] = 500
_force_spin(g4, "EXPRESS")
letter = _first_letter(g4)
assert _buy(g4, letter) >= 1
result = g4.resolve_express("normal")
check("continue normally returns normal, no money",
      result == ("normal", 0))
check("continue normally adds no money",
      g4.players[1]["bank"] == 500)
check("Express mode is not on after normal choice",
      not g4.express_active)

# 8. Express wedge: wrong letter loses the wedge, free, no pass.
g5 = _play_to_round3()
g5.players[1]["bank"] = 300
_force_spin(g5, "EXPRESS")
absent = _absent_consonant(g5)
count = g5.buy_consonant(absent)
check("wrong Express letter reveals none", count == 0)
check("wrong Express letter clears the wedge",
      not g5.express_pending)
check("wrong Express letter costs nothing",
      g5.players[1]["bank"] == 300)
check("wrong Express letter does not pass the turn",
      not g5.must_pass)
check("Express cannot be resolved after a wrong letter",
      g5.resolve_express("express") is None)

# 9. Solving ends Round 3 only, and wins the Prize Puzzle prize.
g6 = _play_to_round3()
assert g6.attempt_solve(g6.phrase)
check("solving sets Round 3 round_over", g6.round_over)
check("solving sets Round 3 round_winner",
      g6.round_winner == g6.current)
check("solving Round 3 wins the prize", g6.prize_won)
check("solving Round 3 does NOT set game_over", not g6.game_over)
check("state after Round 3 solve is round_over",
      g6.state() == "round_over")
check("Round 3 number is still 3", g6.round_number == 3)
bank_after = g6.players[g6.current]["bank"]
check("spin refused after Round 3", g6.spin() == ("none", 0))
check("buy refused after Round 3",
      g6.buy_consonant("Z") is None)
check("solve refused after Round 3",
      not g6.attempt_solve(g6.phrase))
check("bank unchanged after Round 3",
      g6.players[g6.current]["bank"] == bank_after)

# 10. Rounds 1 and 2 still work end to end (regression).
g7 = wof.WheelGame()
g7.start_game(["Ashley", "Player 2", "Player 3"])
assert g7.solve_tossup(g7.tossup_phrase, 0)
g7.start_main_phrase()
check("regression: Round 1 still starts", g7.round_number == 1)
assert g7.attempt_solve(g7.phrase)
check("regression: Round 1 solve ends Round 1 only",
      g7.round_over and not g7.game_over)
g7.start_round_2()
check("regression: Round 2 still starts", g7.round_number == 2)
assert g7.attempt_solve(g7.phrase)
check("regression: Round 2 solve ends Round 2 only",
      g7.round_over and not g7.game_over)

print(f"\n{passed} Round 3 logic tests passed.")
