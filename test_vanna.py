#!/usr/bin/env python3
"""Headless logic tests for Vanna in wheel_of_fortune.py.

Vanna is Miranda Cosgrove (2003-2004) in this Wheel of
Fortune game -- Ashley chose her on 2026-12-01 evening.
She is the board, not a contestant: she is not in
NPC_VOICES or NPC_NAMES, has no bank, no turn and no
place in the Bonus Round. She speaks when a letter is
revealed -- a toss-up letter, a bought letter, or an
NPC's letter -- in her own Fish Audio voice, with the
same key / fallback pattern as Pat and the NPCs.

Rooth is NOT Vanna here: Rooth is saved for Ashley's
other projects, not this game. Ram was tried as Vanna
first and Ashley said she was a little bit too young.

No audio playback, no window, no network. wx and pygame
are stubbed out before import, so only the pure game
logic (WheelGame, VANNA_VOICE_ID, speak_text_vanna,
_fish_audio_tts_bytes) is exercised. Fish Audio calls
use a fake opener, so no real request is ever made.
Run after test_round1.py - test_tossups.py.
"""
import json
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


# 1. Vanna's voice is the verified Miranda Cosgrove model.
check("Vanna voice id is Miranda Cosgrove (2003-2004)",
      wof.VANNA_VOICE_ID
      == "faa5af225825440b872fdbec54e9d6f6")
check("Vanna display name is Vanna, not Miranda",
      wof.VANNA_NAME == "Vanna")
check("Vanna sample is the Miranda Cosgrove sample",
      wof.VANNA_SAMPLE_FILE
      == "miranda-cosgrove-vanna-wheel-sample.mp3")
check("Vanna voice id is not Rooth",
      wof.VANNA_VOICE_ID
      != "59c5b09908a441ac8e6ac936590a5188")
check("Vanna voice id is not Ram",
      wof.VANNA_VOICE_ID
      != "a314bb7cd96b4a80b7b9d77c4fbe4b06")

# 2. Vanna is not a contestant: not an NPC, not a player.
check("Vanna is not in NPC_VOICES",
      "Vanna" not in wof.NPC_VOICES
      and "Miranda Cosgrove" not in wof.NPC_VOICES)
check("Vanna is not in NPC_NAMES",
      "Vanna" not in wof.NPC_NAMES)
check("there are still exactly three NPC voices",
      len(wof.NPC_VOICES) == 3)
check("there are still exactly three NPC names",
      len(wof.NPC_NAMES) == 3)
g = wof.WheelGame()
g.start_game_with_npcs("Ashley")
check("NPC game still has four players: Ashley plus three NPCs",
      len(g.players) == 4)
check("no player in the NPC game is Vanna",
      all(p["name"] != "Vanna" for p in g.players))
check("no player in the NPC game uses Vanna's voice id",
      all(p.get("voice_id") != wof.VANNA_VOICE_ID
          for p in g.players))
g2 = wof.WheelGame()
g2.start_game(["Ashley", "Player 2", "Player 3"])
check("human-only game has no Vanna player either",
      all(p["name"] != "Vanna" for p in g2.players))

# 3. Vanna's spoken lines: reveal text for 0, 1 and many.
g3 = wof.WheelGame()
check("Vanna line for one letter names it once",
      g3.vanna_reveal_text("R", 1)
      == "Vanna shows the letter R. There is 1 R on the board.")
check("Vanna line for several letters counts them",
      g3.vanna_reveal_text("E", 3)
      == "Vanna shows the letter E. There are 3 Es on the board.")
check("Vanna line for no letter says so",
      g3.vanna_reveal_text("Z", 0)
      == "Vanna shows the board. There is no Z on the board.")
check("Vanna line lowercases and trims the letter",
      g3.vanna_reveal_text(" r ", 2)
      == "Vanna shows the letter R. There are 2 Rs on the board.")
check("Vanna line for an empty letter is empty",
      g3.vanna_reveal_text("", 2) == "")
check("Vanna line for a bad count is empty",
      g3.vanna_reveal_text("R", -1) == "")
check("Vanna toss-up line names the letter",
      g3.vanna_tossup_text("T")
      == "Vanna shows the letter T.")
check("Vanna toss-up line for an empty letter is empty",
      g3.vanna_tossup_text("") == "")

# 4. speak_text_vanna uses Vanna's voice id, in English,
# mp3, and never carries the key in the request body.


class _FakeResponse:
    def __init__(self, data):
        self.status = 200
        self.headers = None
        self._data = data

    def read(self):
        return self._data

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
    "Vanna shows the letter R.", "test-key-not-real",
    wof.VANNA_VOICE_ID, _opener=fake)
check("Fish Audio returns Vanna's audio bytes",
      audio == b"fake-mp3-bytes")
sent = json.loads(fake.requests[0].data.decode("utf-8"))
check("Fish Audio request uses Vanna's voice id",
      sent["reference_id"] == wof.VANNA_VOICE_ID)
check("Fish Audio request uses Miranda's voice id, not Rooth's",
      sent["reference_id"]
      != "59c5b09908a441ac8e6ac936590a5188")
check("Fish Audio request is English, mp3",
      sent["language"] == "en" and sent["format"] == "mp3")
check("Fish Audio request never carries the key in its body",
      "test-key-not-real" not in json.dumps(sent))

# 5. speak_text_vanna: without a key file she is refused
# with a plain reason, not a crash -- same fallback as
# Pat and the NPCs, so the Windows voice is used instead.
os.environ.pop("FISH_AUDIO_API_KEY", None)
started, reason = wof.speak_text_vanna("Hello")
check("Vanna voice without a key file is refused, not a crash",
      not started and "key" in reason.lower())

# 6. The other voices are unchanged by adding Vanna.
check("Pat voice id is unchanged",
      wof.PAT_REFERENCE_ID_FALLBACK
      == "b5d8000d37ef4e6aa64306f4152379b5")
check("announcer voice id is Charlie Sheen",
      wof.ANNOUNCER_REFERENCE_ID
      == "d7ebcc271a2242bdb63a18a6bd6aa83f")
check("Christina voice id is unchanged",
      wof.NPC_VOICES["Christina"]
      == "03f3d46500014d31b9c87eea2bbe460e")
check("Clyde McBride voice id is unchanged",
      wof.NPC_VOICES["Clyde McBride"]
      == "4e3d811cbecb43d2ad5efc90cd20102c")
check("Arnold voice id is unchanged",
      wof.NPC_VOICES["Arnold"]
      == "d78b1d40b8a04394b292588cefd760ac")

print(f"\n{passed} Vanna logic tests passed.")
