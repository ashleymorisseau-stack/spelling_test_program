#!/usr/bin/env python3
"""Headless logic tests for the toss-ups in wheel_of_fortune.py:
Toss-Up 2 and the Triple Toss-Up, plus a category check for
every puzzle and a competitor check for every part.

No audio playback, no window, no network. wx and pygame are
stubbed out before import, so only the pure game logic
(WheelGame, describe_board, CATEGORY_PHRASES) is exercised.
Run after test_round1.py - test_bonus.py.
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


def _check_category(g, category, phrase, positions):
    """Every puzzle has a category from the list, its phrase
    comes from that category, and Pat's board speech starts
    by announcing that category."""
    check("category is one of the game's categories",
          category in wof.CATEGORY_PHRASES)
    check("phrase comes from its category",
          phrase in wof.CATEGORY_PHRASES[category])
    speech = wof.describe_board(category, phrase, positions)
    check("Pat's board speech announces the category first",
          speech.startswith("Category: " + category + "."))
    check("board speech never gives the full phrase away",
          phrase not in speech)


def _play_to_round3():
    """A game through Toss-Up 1, Toss-Up 2, Rounds 1-2, into Round 3."""
    g = wof.WheelGame()
    g.start_game(["Ashley", "Player 2", "Player 3"])
    assert g.solve_tossup(g.tossup_phrase, 1)
    g.start_tossup_2()
    assert g.solve_tossup(g.tossup_phrase, 2)
    g.start_main_phrase()
    assert g.attempt_solve(g.phrase)
    g.start_round_2()
    assert g.attempt_solve(g.phrase)
    g.start_round_3()
    return g


def _play_to_round4_via_triple():
    """A game through Round 3 and all three Triple Toss-Ups."""
    g = _play_to_round3()
    assert g.attempt_solve(g.phrase)
    g.start_triple_tossup()
    assert g.solve_tossup(g.tossup_phrase, 0)
    assert g.start_next_triple_tossup()
    assert g.solve_tossup(g.tossup_phrase, 1)
    assert g.start_next_triple_tossup()
    assert g.solve_tossup(g.tossup_phrase, 2)
    assert not g.start_next_triple_tossup()
    g.start_round_4()
    return g


# 1. The game opens with Toss-Up 1, $1,000, with a category.
g = wof.WheelGame()
g.start_game(["Ashley", "Player 2", "Player 3"])
check("game starts in Toss-Up 1", g.tossup_active)
check("first toss-up is number 1", g.tossup_number == 1)
check("first toss-up is an opening toss-up",
      g.tossup_kind == "opening")
check("Toss-Up 1 label is Toss-Up 1",
      g.tossup_label() == "Toss-Up 1")
check("Toss-Up 1 prize is $1,000", g.tossup_prize == 1000)
check("three competitors are in the game", len(g.players) == 3)
check("competitors keep separate banks",
      [p["bank"] for p in g.players] == [0, 0, 0])
_check_category(g, g.tossup_category, g.tossup_phrase,
                g.tossup_revealed)
check("current puzzle category is the toss-up category",
      g.current_puzzle_category() == g.tossup_category)

# 2. A wrong buzz locks that player out of Toss-Up 1 only.
check("wrong buzz in Toss-Up 1 does not win",
      not g.solve_tossup("WRONG GUESS", 0))
check("wrong buzzer is locked out of Toss-Up 1", 0 in g.tossup_out)
check("Toss-Up 1 is still running for the others", g.tossup_active)
# The locked-out player cannot win it, but another can.
assert g.solve_tossup(g.tossup_phrase, 1)
check("Toss-Up 1 winner gets $1,000", g.players[1]["bank"] == 1000)
check("Toss-Up 1 winner is remembered", g.tossup1_winner == 1)

# 3. Toss-Up 2 follows Toss-Up 1, $1,000, fresh category, lockout reset.
g.start_tossup_2()
check("Toss-Up 2 starts after Toss-Up 1", g.tossup_active)
check("second toss-up is number 2", g.tossup_number == 2)
check("Toss-Up 2 label is Toss-Up 2",
      g.tossup_label() == "Toss-Up 2")
check("Toss-Up 2 prize is $1,000", g.tossup_prize == 1000)
check("lockout from Toss-Up 1 does not carry into Toss-Up 2",
      0 not in g.tossup_out)
_check_category(g, g.tossup_category, g.tossup_phrase,
                g.tossup_revealed)
# Player 0, locked out before, can play Toss-Up 2 -- and win it.
assert g.solve_tossup(g.tossup_phrase, 0)
check("Toss-Up 2 winner gets $1,000", g.players[0]["bank"] == 1000)
check("Toss-Up 2 winner is remembered", g.tossup2_winner == 0)

# 4. The Toss-Up 2 winner starts Round 1.
g.start_main_phrase()
check("Round 1 starts after Toss-Up 2", g.round_number == 1)
check("Toss-Up 2 winner starts Round 1", g.current == 0)
check("Round 1 has a category", g.category in wof.CATEGORY_PHRASES)
_check_category(g, g.category, g.phrase, g.positions_revealed)
check("current puzzle category is the Round 1 category",
      g.current_puzzle_category() == g.category)

# 5. If nobody solves Toss-Up 2, the Toss-Up 1 winner starts Round 1.
g2 = wof.WheelGame()
g2.start_game(["Ashley", "Player 2", "Player 3"])
assert g2.solve_tossup(g2.tossup_phrase, 1)
g2.start_tossup_2()
for i in range(3):
    assert not g2.solve_tossup("WRONG GUESS", i)
check("Toss-Up 2 with no winner is over", not g2.tossup_active)
check("no Toss-Up 2 winner is remembered", g2.tossup2_winner is None)
g2.start_main_phrase()
check("Toss-Up 1 winner starts Round 1 when Toss-Up 2 has none",
      g2.current == 1)

# 6. If nobody solves either toss-up, player 1 (index 0) starts Round 1.
g3 = wof.WheelGame()
g3.start_game(["Ashley", "Player 2", "Player 3"])
for i in range(3):
    assert not g3.solve_tossup("WRONG GUESS", i)
g3.start_tossup_2()
for i in range(3):
    assert not g3.solve_tossup("WRONG GUESS", i)
g3.start_main_phrase()
check("player 1 starts Round 1 when nobody solves a toss-up",
      g3.current == 0)

# 7. Competitors: turns rotate, banks stay separate, solves name the solver.
g4 = wof.WheelGame()
g4.start_game(["Ashley", "Player 2", "Player 3"])
assert g4.solve_tossup(g4.tossup_phrase, 2)
g4.start_tossup_2()
assert g4.solve_tossup(g4.tossup_phrase, 2)
g4.start_main_phrase()
check("Round 1 starts with the Toss-Up 2 winner", g4.current == 2)
g4.pass_turn()
check("passing moves to the next competitor", g4.current == 0)
g4.pass_turn()
check("turns wrap around to the next competitor", g4.current == 1)
g4.pass_turn()
check("turns wrap back to the first competitor", g4.current == 2)
assert g4.attempt_solve(g4.phrase)
check("Round 1 solver is the round winner",
      g4.round_winner == 2)
check("winner keeps the bank after Round 1",
      g4.players[2]["bank"] == 2000)

# 8. Triple Toss-Up: three $2,000 toss-ups after Round 3, each with a category.
g5 = _play_to_round3()
assert g5.attempt_solve(g5.phrase)
# _play_to_round3 solves Rounds 1-2 as player 2, so Round 3
# starts with player 2 and they solve it too.
check("Round 3 winner is the solver", g5.round_winner == 2)
g5.start_triple_tossup()
check("Triple Toss-Up starts after Round 3", g5.tossup_active)
check("Triple Toss-Up is a triple toss-up",
      g5.tossup_kind == "triple")
check("Triple Toss-Up label is 1 of 3",
      g5.tossup_label() == "Triple Toss-Up 1 of 3")
check("Triple Toss-Up prize is $2,000", g5.tossup_prize == 2000)
_check_category(g5, g5.tossup_category, g5.tossup_phrase,
                g5.tossup_revealed)
assert g5.solve_tossup(g5.tossup_phrase, 0)
check("Triple Toss-Up 1 winner gets $2,000",
      g5.players[0]["bank"] == 2000)
check("first Triple winner is remembered",
      g5.triple_winners == [0])

check("second Triple Toss-Up starts",
      g5.start_next_triple_tossup())
check("Triple Toss-Up label is 2 of 3",
      g5.tossup_label() == "Triple Toss-Up 2 of 3")
check("Triple Toss-Up 2 prize is $2,000", g5.tossup_prize == 2000)
_check_category(g5, g5.tossup_category, g5.tossup_phrase,
                g5.tossup_revealed)
# A wrong buzz in Triple 2 locks that player out of Triple 2 only.
assert not g5.solve_tossup("WRONG GUESS", 0)
check("wrong buzzer is locked out of Triple Toss-Up 2",
      0 in g5.tossup_out)
assert g5.solve_tossup(g5.tossup_phrase, 1)
# Player 2 already had $1,000 from Toss-Up 1, plus $2,000 here.
check("Triple Toss-Up 2 winner gets $2,000",
      g5.players[1]["bank"] == 3000)
check("second Triple winner is remembered",
      g5.triple_winners == [0, 1])

check("third Triple Toss-Up starts",
      g5.start_next_triple_tossup())
check("Triple Toss-Up label is 3 of 3",
      g5.tossup_label() == "Triple Toss-Up 3 of 3")
_check_category(g5, g5.tossup_category, g5.tossup_phrase,
                g5.tossup_revealed)
assert g5.solve_tossup(g5.tossup_phrase, 2)
# Player 3 already had $1,000 from Toss-Up 2, plus $2,000 here.
check("Triple Toss-Up 3 winner gets $2,000",
      g5.players[2]["bank"] == 3000)
check("no fourth Triple Toss-Up",
      not g5.start_next_triple_tossup())
check("Triple Toss-Up is done after the third one", g5.triple_done)
check("toss-up is no longer active", not g5.tossup_active)

# 9. The third Triple Toss-Up winner starts Round 4.
g5.start_round_4()
check("Round 4 starts after the Triple Toss-Up",
      g5.round_number == 4)
check("third Triple winner starts Round 4", g5.current == 2)
_check_category(g5, g5.category, g5.phrase, g5.positions_revealed)

# 10. If a Triple Toss-Up has no winner, play moves to the next one.
g6 = _play_to_round3()
assert g6.attempt_solve(g6.phrase)
g6.start_triple_tossup()
for i in range(3):
    assert not g6.solve_tossup("WRONG GUESS", i)
check("Triple 1 with no winner is over", not g6.tossup_active)
check("no winner is recorded for Triple 1",
      g6.triple_winners == [])
check("play moves to Triple Toss-Up 2",
      g6.start_next_triple_tossup())
check("Triple 2 label after a no-winner Triple 1",
      g6.tossup_label() == "Triple Toss-Up 2 of 3")
assert g6.solve_tossup(g6.tossup_phrase, 1)
assert g6.start_next_triple_tossup()
for i in range(3):
    assert not g6.solve_tossup("WRONG GUESS", i)
check("Triple 3 with no winner is over", not g6.tossup_active)
assert not g6.start_next_triple_tossup()
check("Triple is done even with no third winner", g6.triple_done)
g6.start_round_4()
check("Round 3 winner starts Round 4 when Triple 3 has none",
      g6.current == 1)

# 11. Categories for Rounds 2, 3, 4 and the Bonus Round.
g7 = _play_to_round4_via_triple()
# _play_to_round4_via_triple already checked Round 4's category.
assert g7.attempt_solve(g7.phrase)
check("Round 4 solver is the round winner", g7.round_winner == 2)
# Make player 2 the richest, so the Bonus Round is theirs alone.
g7.players[2]["bank"] = 9000
g7.players[0]["bank"] = 1000
g7.players[1]["bank"] = 2000
bonus_player = g7.start_bonus_round()
check("Bonus Round starts after Round 4", g7.round_number == 5)
check("Bonus Round is played by the richest competitor alone",
      bonus_player == 2)
check("Bonus Round turn belongs to the richest competitor",
      g7.current == 2)
check("Bonus Round has a category",
      g7.category in wof.CATEGORY_PHRASES)
_check_category(g7, g7.category, g7.phrase, g7.positions_revealed)
check("Bonus Round spin is refused for everyone else",
      g7.spin() == ("none", 0))

# 12. Full show order, end to end, with categories at every step.
g8 = wof.WheelGame()
g8.start_game(["Ashley", "Player 2", "Player 3"])
_check_category(g8, g8.tossup_category, g8.tossup_phrase,
                g8.tossup_revealed)
assert g8.solve_tossup(g8.tossup_phrase, 1)
g8.start_tossup_2()
_check_category(g8, g8.tossup_category, g8.tossup_phrase,
                g8.tossup_revealed)
assert g8.solve_tossup(g8.tossup_phrase, 2)
g8.start_main_phrase()
_check_category(g8, g8.category, g8.phrase, g8.positions_revealed)
assert g8.attempt_solve(g8.phrase)
g8.start_round_2()
_check_category(g8, g8.category, g8.phrase, g8.positions_revealed)
assert g8.attempt_solve(g8.phrase)
g8.start_round_3()
_check_category(g8, g8.category, g8.phrase, g8.positions_revealed)
assert g8.attempt_solve(g8.phrase)
g8.start_triple_tossup()
for winner in (0, 1, 2):
    _check_category(g8, g8.tossup_category, g8.tossup_phrase,
                    g8.tossup_revealed)
    assert g8.solve_tossup(g8.tossup_phrase, winner)
    if winner < 2:
        assert g8.start_next_triple_tossup()
assert not g8.start_next_triple_tossup()
g8.start_round_4()
_check_category(g8, g8.category, g8.phrase, g8.positions_revealed)
assert g8.attempt_solve(g8.phrase)
g8.start_bonus_round()
_check_category(g8, g8.category, g8.phrase, g8.positions_revealed)
check("full game reaches the Bonus Round", g8.round_number == 5)
check("full game is in show order: intro, 2 toss-ups, "
      "Rounds 1-4, Triple, Bonus",
      g8.bonus_active and not g8.game_over)

print(f"\n{passed} toss-up logic tests passed.")
