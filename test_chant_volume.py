#!/usr/bin/env python3
"""Headless logic tests for the chant volume in wheel_of_fortune.py.

Ashley asked 2026-12-01 evening for the chant turned up
so she can hear it before she plays. The chant plays
first, alone, at full volume: CHANT_VOLUME is 1.0, the
loudest pygame Sound volume allows, and on_intro_tick
passes that volume for the chant only.

No audio playback, no window, no network. wx and pygame
are stubbed out before import, so only the pure game
logic is exercised.
"""
import inspect
import os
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

passed = 0


def check(name, cond):
    global passed
    assert cond, "FAIL: " + name
    passed += 1
    print("ok - " + name)


check("chant file is chant.mp3", wof.CHANT_FILE == "chant.mp3")
check("chant volume is full volume, 1.0", wof.CHANT_VOLUME == 1.0)
check("chant volume is the pygame maximum, not over 1.0",
      0.0 <= wof.CHANT_VOLUME <= 1.0)
check("chant is still first in the intro, alone",
      wof.INTRO_STEPS[0][1] == wof.CHANT_FILE)
check("intro order is still chant/theme/clapping/announcer/Pat",
      [f for _d, f in wof.INTRO_STEPS] == [
          "chant.mp3", "Theme Song 30 Seconds.mp3",
          "Clapping.mp3", "Announcer Opening.mp3",
          "Host Pat Sajak Welcome.mp3"])
check("_play_file_sound accepts a volume argument",
      "volume" in inspect.signature(
          wof.WheelFrame._play_file_sound).parameters)
check("on_intro_tick passes full volume for the chant",
      "volume=CHANT_VOLUME" in inspect.getsource(
          wof.WheelFrame.on_intro_tick))
check("no other intro step is given the chant volume",
      inspect.getsource(wof.WheelFrame.on_intro_tick).count(
          "volume=CHANT_VOLUME") == 1)

print(f"\n{passed} chant volume logic tests passed.")
