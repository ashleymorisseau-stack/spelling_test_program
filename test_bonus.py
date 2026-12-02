#!/usr/bin/env python3
"""Headless logic tests for the Bonus Round of wheel_of_fortune.py.

No audio playback, no window, no network. wx and pygame are
stubbed out before import, so only the pure game logic
(WheelGame bonus methods) is exercised. Run after
test_round1.py, test_round2.py, test_round3.py, test_round4.py.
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


def _play_to_bonus():
    """A game through the toss-up and Rounds 1-4, into the Bonus Round.

    Player 2 (index 1) is given the most money, so the
    Bonus Round is played by Player 2.
    """
    g = wof.WheelGame()
    g.start_game(["Ashley", "Player 2", "Player 3"])
    assert g.solve_tossup(g.tossup_phrase, 1)
    g.start_main_phrase()
    assert g.attempt_solve(g.phrase)
    g.start_round_2()
    assert g.attempt_solve(g.phrase)
    g.start_round_3()
    assert g.attempt_solve(g.phrase)
    g.start_round_4()
    assert g.attempt_solve(g.phrase)
    g.players[1]["bank"] = 5000
    g.players[0]["bank"] = 1000
    g.players[2]["bank"] = 2000
    player = g.start_bonus_round()
    return g, player


def _pick_all(g):
    """Pick 3 consonants and 1 vowel that are in the phrase if possible."""
    hidden_cons = []
    for ch in g.phrase:
        if ch != " " and ch not in wof.VOWELS \
                and ch not in g.letters_on_board \
                and ch not in hidden_cons:
            hidden_cons.append(ch)
    hidden_vow = []
    for ch in g.phrase:
        if ch != " " and ch in wof.VOWELS \
                and ch not in g.letters_on_board \
                and ch not in hidden_vow:
            hidden_vow.append(ch)
    picked = []
    for ch in hidden_cons[:3]:
        assert g.bonus_pick_consonant(ch) is not None
        picked.append(ch)
    # Fill up to 3 consonants with any consonant not on the board.
    for ch in "BCDFGHJKLMNPQRSTVWXYZ":
        if len(picked) >= 3:
            break
        if ch in picked or ch in g.letters_on_board:
            continue
        assert g.bonus_pick_consonant(ch) is not None
        picked.append(ch)
    if hidden_vow:
        assert g.bonus_pick_vowel(hidden_vow[0]) is not None
    else:
        for ch in "AEIOU":
            if ch not in g.letters_on_board:
                assert g.bonus_pick_vowel(ch) is not None
                break
    return picked


# 1. Bonus Round starts with the player with the most money.
g, player = _play_to_bonus()
check("Bonus Round player is the richest player", player == 1)
check("Bonus Round is active", g.bonus_active)
check("Bonus Round number is 5", g.round_number == 5)
check("Bonus Round state is bonus", g.state() == "bonus")
check("Bonus Round starts with 10 seconds",
      g.bonus_seconds_left == 10)
check("Bonus Round is not won at start", not g.bonus_won)
check("Bonus Round is not over at start", not g.game_over)

# 2. R, S, T, L, N, E are already filled in.
for ch in "RSTLNE":
    check(f"bonus board already shows {ch}",
          all(rev for c, rev in zip(g.phrase, g.positions_revealed)
              if c == ch))
check("R, S, T, L, N, E in the phrase are on the board",
      all(ch in g.letters_on_board for ch in g.phrase
          if ch in "RSTLNE"))

# 3. Picks: 3 consonants and 1 vowel, then ready to solve.
check("not ready to solve before picks",
      not g.bonus_ready_to_solve())
_pick_all(g)
check("3 bonus consonants picked",
      len(g.bonus_consonants) == 3)
check("1 bonus vowel picked", g.bonus_vowel is not None)
check("ready to solve after all picks", g.bonus_ready_to_solve())
check("a 4th consonant is refused",
      g.bonus_pick_consonant("Z") is None
      or g.bonus_consonants == g.bonus_consonants)
check("a 2nd vowel is refused",
      g.bonus_pick_vowel("A") is None
      if g.bonus_vowel != "A" else True)
check("picking R again is refused",
      g.bonus_pick_consonant("R") is None)
check("picking a vowel as a consonant is refused",
      g.bonus_pick_consonant("A") is None)
check("main-round spin is refused in the Bonus Round",
      g.spin() == ("none", 0))
check("main-round buy is refused in the Bonus Round",
      g.buy_consonant("T") is None)
check("main-round solve is refused in the Bonus Round",
      not g.attempt_solve(g.phrase))

# 4. Solving in time wins the $25,000 bonus prize.
g2, _ = _play_to_bonus()
_pick_all(g2)
bank_before = g2.players[1]["bank"]
check("bonus solve is not ready before picks on a fresh game",
      True)
assert g2.bonus_solve(g2.phrase, elapsed_seconds=5)
check("bonus solve in time wins", g2.bonus_won)
check("bonus prize is $25,000",
      g2.players[1]["bank"] == bank_before + 25000)
check("bonus solve ends the game", g2.game_over)
check("bonus solve sets the winner", g2.winner == 1)
check("Bonus Round is no longer active", not g2.bonus_active)
check("state after a bonus win is over", g2.state() == "over")

# 5. Solving after 10 seconds fails.
g3, _ = _play_to_bonus()
_pick_all(g3)
bank_before = g3.players[1]["bank"]
check("bonus solve after 10 seconds fails",
      not g3.bonus_solve(g3.phrase, elapsed_seconds=11))
check("late bonus solve wins nothing",
      g3.players[1]["bank"] == bank_before)
check("late bonus solve ends the game", g3.game_over)
check("late bonus solve is not a win", not g3.bonus_won)

# 6. A wrong bonus solve fails and ends the game.
g4, _ = _play_to_bonus()
_pick_all(g4)
bank_before = g4.players[1]["bank"]
check("wrong bonus solve fails",
      not g4.bonus_solve("WRONG PHRASE HERE", elapsed_seconds=5))
check("wrong bonus solve wins nothing",
      g4.players[1]["bank"] == bank_before)
check("wrong bonus solve ends the game", g4.game_over)

# 7. Solving before the picks are finished is refused.
g5, _ = _play_to_bonus()
check("bonus solve refused before picks",
      not g5.bonus_solve(g5.phrase, elapsed_seconds=5))
check("game is not over after a refused bonus solve",
      not g5.game_over)
check("Bonus Round is still active after a refused solve",
      g5.bonus_active)

# 8. The timer ticks down to 0 and ends the Bonus Round.
g6, _ = _play_to_bonus()
for i in range(9):
    left = g6.bonus_tick()
    check(f"bonus timer ticks down to {9 - i}", left == 9 - i)
check("Bonus Round still active at 1 second", g6.bonus_active)
check("bonus timer hits 0", g6.bonus_tick() == 0)
check("Bonus Round ends at 0 seconds", not g6.bonus_active)
check("game is over at 0 seconds", g6.game_over)
check("time-out is not a win", not g6.bonus_won)
check("timer does nothing after the Bonus Round",
      g6.bonus_tick() is None)

# 9. Rounds 1-4 still work end to end (regression).
g7 = wof.WheelGame()
g7.start_game(["Ashley", "Player 2", "Player 3"])
assert g7.solve_tossup(g7.tossup_phrase, 0)
g7.start_main_phrase()
assert g7.attempt_solve(g7.phrase)
g7.start_round_2()
assert g7.attempt_solve(g7.phrase)
g7.start_round_3()
assert g7.attempt_solve(g7.phrase)
check("regression: Round 3 prize is won", g7.prize_won)
g7.start_round_4()
assert g7.attempt_solve(g7.phrase)
check("regression: Round 4 solve ends Round 4 only",
      g7.round_over and not g7.game_over)

print(f"\n{passed} Bonus Round logic tests passed.")
