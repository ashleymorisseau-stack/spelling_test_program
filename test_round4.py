#!/usr/bin/env python3
"""Headless logic tests for Round 4 of wheel_of_fortune.py.

No audio playback, no window, no network. wx and pygame are
stubbed out before import, so only the pure game logic
(WheelGame, WHEEL_SPACES_ROUND4, host_spin) is exercised.
Run after test_round1.py, test_round2.py, test_round3.py.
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


def _play_to_round4():
    """A game through the toss-up and Rounds 1-3, into Round 4."""
    g = wof.WheelGame()
    g.start_game(["Ashley", "Player 2", "Player 3"])
    assert g.solve_tossup(g.tossup_phrase, 1)
    g.start_main_phrase()
    assert g.attempt_solve(g.phrase)
    g.start_round_2()
    assert g.attempt_solve(g.phrase)
    g.start_round_3()
    assert g.attempt_solve(g.phrase)
    assert g.prize_won
    g.start_round_4()
    return g


def _force_host_spin(g, wedge):
    orig = wof.random.choice
    wof.random.choice = lambda seq: wedge
    try:
        return g.host_spin()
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


# 1. Round 4 wheel values.
dollars4 = [s for s in wof.WHEEL_SPACES_ROUND4 if isinstance(s, int)]
specials4 = [s for s in wof.WHEEL_SPACES_ROUND4 if isinstance(s, str)]
check("Round 4 wheel has 24 wedges",
      len(wof.WHEEL_SPACES_ROUND4) == 24)
check("Round 4 wheel has 22 dollar wedges", len(dollars4) == 22)
check("Round 4 wheel top value is $5,000", max(dollars4) == 5000)
check("Round 4 dollars are $500-$900 except the $5,000 top",
      all(500 <= d <= 900 or d == 5000 for d in dollars4))
check("Round 4 wheel has BANKRUPT and BANKRUPTCY",
      "BANKRUPT" in specials4 and "BANKRUPTCY" in specials4)
check("Round 4 wheel has no Mystery or Express wedges",
      not any(s.startswith("MYSTERY") or s == "EXPRESS"
              for s in specials4))
check("wheel_spaces_for_round(4) is the Round 4 wheel",
      wof.wheel_spaces_for_round(4) is wof.WHEEL_SPACES_ROUND4)

# 2. Round 4 starts after Round 3, with the Round 3 winner.
g = _play_to_round4()
check("Round 4 starts after Round 3", g.round_number == 4)
check("Round 4 is not over at start", not g.round_over)
check("Round 3 winner starts Round 4", g.current == 1)
check("Round 4 phrase is set and fresh", bool(g.phrase))
check("Round 4 is the speed-up round", g.speedup_active)
check("no speed-up value before the host spins",
      g.speedup_value == 0)
check("Round 4 state is not_spun", g.state() == "not_spun")

# 3. A guess before the host spins is refused.
check("speed-up guess refused before the host spins",
      _buy(g, _first_letter(g)) is None)

# 4. Host spin: no money yet, value kept for the guesses.
bank_before = g.players[1]["bank"]
kind, value = _force_host_spin(g, 800)
check("host spin returns dollars", (kind, value) == ("dollars", 800))
check("host spin adds no money yet",
      g.players[1]["bank"] == bank_before)
check("host spin value is kept", g.speedup_value == 800)
check("host spin refused twice in a turn",
      g.host_spin() == ("none", 0))
check("spin() in Round 4 is the host spin",
      g.spin() == ("none", 0))

# 5. Speed-up guess: free, correct letter is worth the host value.
letter = _first_letter(g)
count = _buy(g, letter)
check("speed-up guess reveals at least one", count >= 1)
check("speed-up guess is free and pays the host value",
      g.players[1]["bank"] == bank_before + 800 * count)
check("speed-up value stays for the next guess",
      g.speedup_value == 800)

# 6. Speed-up guess: wrong letter passes the turn.
g2 = _play_to_round4()
g2.players[1]["bank"] = 1000
_force_host_spin(g2, 600)
absent = _absent_consonant(g2)
count = g2.buy_consonant(absent)
check("wrong speed-up letter reveals none", count == 0)
check("wrong speed-up letter costs nothing",
      g2.players[1]["bank"] == 1000)
check("wrong speed-up letter passes the turn", g2.must_pass)
check("speed-up value is cleared after a wrong letter",
      g2.speedup_value == 0)

# 7. Host spin landing on Bankrupt wipes the bank and passes.
g3 = _play_to_round4()
g3.players[1]["bank"] = 2000
kind, value = _force_host_spin(g3, "BANKRUPT")
check("host Bankrupt returns special",
      (kind, value) == ("special", "BANKRUPT"))
check("host Bankrupt wipes the bank", g3.players[1]["bank"] == 0)
check("host Bankrupt forces a pass", g3.must_pass)

# 8. Passing clears the speed-up value for the next player.
g4 = _play_to_round4()
_force_host_spin(g4, 700)
letter = _first_letter(g4)
assert _buy(g4, letter) >= 1
g4.pass_turn()
check("passing clears the speed-up value", g4.speedup_value == 0)
check("passing moves to the next player", g4.current == 2)
check("passing clears must_pass", not g4.must_pass)

# 9. Solving ends Round 4 only, not the whole game.
g5 = _play_to_round4()
assert g5.attempt_solve(g5.phrase)
check("solving sets Round 4 round_over", g5.round_over)
check("solving sets Round 4 round_winner",
      g5.round_winner == g5.current)
check("solving Round 4 does NOT set game_over", not g5.game_over)
check("state after Round 4 solve is round_over",
      g5.state() == "round_over")
check("Round 4 number is still 4", g5.round_number == 4)
bank_after = g5.players[g5.current]["bank"]
check("spin refused after Round 4", g5.spin() == ("none", 0))
check("host spin refused after Round 4",
      g5.host_spin() == ("none", 0))
check("buy refused after Round 4",
      g5.buy_consonant("Z") is None)
check("bank unchanged after Round 4",
      g5.players[g5.current]["bank"] == bank_after)

# 10. Rounds 1-3 still work end to end (regression).
g6 = wof.WheelGame()
g6.start_game(["Ashley", "Player 2", "Player 3"])
assert g6.solve_tossup(g6.tossup_phrase, 0)
g6.start_main_phrase()
assert g6.attempt_solve(g6.phrase)
check("regression: Round 1 solve ends Round 1 only",
      g6.round_over and not g6.game_over)
g6.start_round_2()
assert g6.attempt_solve(g6.phrase)
check("regression: Round 2 solve ends Round 2 only",
      g6.round_over and not g6.game_over)
g6.start_round_3()
assert g6.attempt_solve(g6.phrase)
check("regression: Round 3 solve ends Round 3 only",
      g6.round_over and not g6.game_over)
check("regression: Round 3 prize is won", g6.prize_won)

print(f"\n{passed} Round 4 logic tests passed.")
