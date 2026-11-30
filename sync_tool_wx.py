"""
Spelling Fortune - Sync Tool (wxPython).

An accessible push / pull program for Ashley, so she never has to
use the Command Prompt to update Spelling Fortune.

What it does:
  - Pull Latest Update: fetch first, then pull with rebase and
    autostash, so local changes or a stash do not stop it
    getting updates. It writes pull_result.txt in this folder,
    saying in plain words whether the pull worked.
  - Push My Changes: pull the latest changes first, so the push
    is not rejected for being behind. Then it adds every new
    and changed file, commits only if there is something new,
    and pushes to GitHub. pull_result.txt is never pushed.
    If the first push is rejected, it pulls again and tries
    the push once more by itself.

This tool is for the spelling_test_program repo on GitHub
(ashleymorisseau-stack/spelling_test_program), the repo that
holds the Spelling Fortune game, wheel_of_fortune.py.

Progress beeps and spoken messages, for both Pull and Push:
  - Starting: one beep (880 Hz, 150 ms), spoken
    "Starting the pull, Ashley." / "Starting the push, Ashley."
  - Halfway: a different beep (770 Hz, 150 ms), spoken
    "Halfway done, Ashley."
  - Almost done: a different beep (990 Hz, 150 ms), spoken
    "Almost done, Ashley."
  - Done: two high happy beeps (880 Hz for 250 ms, then
    1320 Hz for 400 ms), spoken "Pull successful, Ashley!
    It's done." / "Push successful, Ashley, it's on GitHub."
  - Failed, with the reason why: one low beep (220 Hz,
    500 ms), spoken "Pull did not finish, Ashley." /
    "Push did not finish, Ashley.", followed by the plain
    reason -- no internet, sign-in, conflict, no remote,
    or not a git folder.
  - Not finished at all: the same low beep and the same
    "did not finish" spoken message as a failure, so Ashley
    always hears when it has not done it at all, not just
    when it fails part-way.
  - Nothing new to push: one medium beep (660 Hz, 250 ms),
    spoken "Nothing new to push, Ashley. Everything is
    already on GitHub."
  - It speaks out loud with the Windows voice at every step
    above, using Ashley, her real name. If speech is not
    available, the words are still in the log, the note file
    is still written, and the beeps still play.

How to run it on the PC:
  1. Put this file inside the spelling_test_program folder.
  2. If wxPython is not installed yet, open a Command Prompt
     once and run:  pip install wxPython
  3. After that, just double-click sync_tool_wx.py.
     No typing needed. Or run:  python sync_tool_wx.py

Keyboard, for NVDA:
  - Tab moves between the buttons and the log.
  - Enter or Space presses the button that has focus.
  - Alt+P is Pull Latest Update, Alt+H is Push My Changes,
    Alt+Q is Quit. (P is used for Pull only, so it can never
    start a push by mistake.)
  - The buttons are switched off while a pull or push is
    running, so it cannot be started twice by accident.
  - Every step is written into a read-only log box that
    NVDA can read back at any time.

This file is a separate tool. It is not part of the game: it
does not change the game, and the game does not need it to run.
"""

import datetime
import os
import shutil
import subprocess
import sys
import threading

try:
    import wx
except ImportError:
    print("wxPython is not installed, so the Sync Tool cannot open.")
    print("Install it once with: pip install wxPython")
    print("Then double-click sync_tool_wx.py again.")
    sys.exit(1)

try:
    import winsound

    def beep(freq, ms):
        """One progress beep on Windows. Silent elsewhere."""
        try:
            winsound.Beep(freq, ms)
        except Exception:
            pass
except ImportError:
    def beep(freq, ms):
        pass


def speak(text):
    """Speak one message with the Windows voice, best effort.

    Runs in its own thread so it never blocks git or the
    window. If speech is not available, it just does nothing:
    the words are still in the log.
    """
    def _speak():
        try:
            safe = text.replace('"', "'")
            subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    'try { Add-Type -AssemblyName System.Speech; '
                    '$s = New-Object System.Speech.Synthesis.'
                    'SpeechSynthesizer; $s.Speak("%s"); } catch { }'
                    % safe,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=30,
            )
        except Exception:
            pass

    threading.Thread(target=_speak, daemon=True).start()


def beep_start():
    beep(880, 150)


def beep_halfway():
    beep(770, 150)


def beep_almost():
    beep(990, 150)


def beep_done():
    beep(880, 250)
    beep(1320, 400)


def beep_failed():
    beep(220, 500)


def beep_nothing_new():
    beep(660, 250)


# ---------------------------------------------------------------------------
# Plain git logic. These functions do not need wx at all, so they can be
# tested on their own. Every message they write is plain spoken English.
# ---------------------------------------------------------------------------

REPO_URL = "https://github.com/ashleymorisseau-stack/spelling_test_program.git"


def find_git():
    """Return the path to git, or None if git is not installed."""
    return shutil.which("git")


def is_git_repo(folder):
    """True if folder looks like a git checkout (has a .git folder)."""
    return os.path.isdir(os.path.join(folder, ".git"))


def has_remote(folder):
    """True if this checkout has a remote called origin."""
    try:
        proc = subprocess.run(
            ["git", "remote"],
            cwd=folder,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        return "origin" in proc.stdout.split()
    except Exception:
        return False


def run_git(args, folder, log):
    """Run one git command, streaming each output line to log().

    Returns (exit code, all output as one string). Never raises:
    a failure to start git is logged in plain words.
    """
    try:
        proc = subprocess.Popen(
            ["git"] + args,
            cwd=folder,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        log("Git is not installed on this computer, so I cannot "
            "run git. Please install Git and try again.")
        return 1, ""
    except Exception as exc:
        log("Git did not start. The problem was: %s" % exc)
        return 1, ""
    out_lines = []
    for line in proc.stdout:
        line = line.rstrip("\n")
        if line:
            out_lines.append(line)
            log(line)
    proc.wait()
    return proc.returncode, "\n".join(out_lines)


def explain_failure(output):
    """Plain-words reason for a failed git step, from its output."""
    low = output.lower()
    if ("could not resolve host" in low or "failed to connect" in low
            or "network is unreachable" in low
            or "connection timed out" in low
            or "unable to access" in low):
        return ("There is no internet connection to GitHub right "
                "now. Please check the internet, then try again.")
    if ("authentication failed" in low or "could not read username" in low
            or "403" in low or "401" in low):
        return ("GitHub did not accept the sign-in on this PC. "
                "Please check the sign-in, then try again.")
    if "conflict" in low:
        return ("Your changes conflict with GitHub. Please ask "
                "Muse for help before pulling again.")
    if "not a git repository" in low:
        return ("This folder is not a git folder. Please put this "
                "file inside the spelling_test_program folder and "
                "try again.")
    if "does not appear to be a git repository" in low or "no remote" in low:
        return ("This folder does not know where to pull from yet. "
                "It needs a remote added first.")
    return ("The pull did not finish. Please try running it again, "
            "and tell Muse what GitHub said above.")


def write_pull_note(folder, ok, detail):
    """Write pull_result.txt, saying in plain words if it worked."""
    try:
        now = datetime.datetime.now().strftime("%a %m/%d/%Y %H:%M:%S")
        with open(os.path.join(folder, "pull_result.txt"),
                  "w", encoding="utf-8") as f:
            if ok:
                f.write("Pull successful, Ashley! It's done.\n\n")
                f.write("Date and time: %s\n\n" % now)
                f.write(detail + "\n")
            else:
                f.write("Pull did not finish, Ashley.\n\n")
                f.write("Date and time: %s\n\n" % now)
                f.write(detail + "\n")
    except Exception:
        pass


def _commit_message():
    """Date and time in the commit message."""
    now = datetime.datetime.now()
    return "Update from PC on %s - Spelling Fortune" % (
        now.strftime("%a %m/%d/%Y %H:%M:%S"),
    )


def _pull_first(folder, log):
    """Fetch, then pull with rebase and autostash. Returns True on ok."""
    code, out = run_git(["fetch", "origin"], folder, log)
    if code != 0:
        return False, out
    code, out2 = run_git(
        ["pull", "--rebase", "--autostash", "--no-edit"], folder, log)
    return code == 0, out + "\n" + out2


def do_pull(folder, log):
    """Pull the latest Spelling Fortune changes from GitHub.

    Returns True if the pull finished, False if it did not.
    """
    beep_start()
    speak("Starting the pull, Ashley.")
    log("Starting the pull now, Ashley...")
    if find_git() is None:
        beep_failed()
        msg = ("Git is not installed on this computer, so I cannot "
               "pull the update. Please install Git and try again.")
        log(msg)
        speak("Pull did not finish, Ashley, because Git is not installed.")
        write_pull_note(folder, False, msg)
        return False
    if not is_git_repo(folder):
        beep_failed()
        msg = ("This folder is not a git folder, so I cannot pull "
               "from here. Put this file inside the "
               "spelling_test_program folder and try again.")
        log(msg)
        speak("Pull did not finish, Ashley, because this folder is "
              "not a git folder.")
        write_pull_note(folder, False, msg)
        return False
    if not has_remote(folder):
        beep_failed()
        msg = ("This folder does not know where to pull from yet. "
               "It needs a remote added first: git remote add "
               "origin %s, then pull again." % REPO_URL)
        log(msg)
        speak("Pull did not finish, Ashley, because this folder has "
              "no remote yet.")
        write_pull_note(folder, False, msg)
        return False
    beep_halfway()
    speak("Halfway done, Ashley. The pull is running now.")
    log("Halfway done, Ashley. Pulling the latest Spelling "
        "Fortune changes from GitHub...")
    ok, out = _pull_first(folder, log)
    if not ok:
        beep_failed()
        reason = explain_failure(out)
        log("The pull did not finish, Ashley.")
        log("In plain words: " + reason)
        speak("Pull did not finish, Ashley. " + reason)
        write_pull_note(folder, False, reason)
        return False
    beep_almost()
    speak("Almost done, Ashley.")
    log("Almost done, Ashley. The pull finished. Now I am writing "
        "your note.")
    if "Already up to date" in out:
        detail = ("Everything was already up to date. Nothing new "
                  "came down.")
    else:
        detail = ("New changes came down from GitHub. Here is what "
                  "changed:\n" + out)
    write_pull_note(folder, True, detail)
    beep_done()
    log("Pull successful, Ashley! It's done.")
    log(detail)
    log("I wrote a little note for you in this folder called "
        "pull_result.txt. It says the pull worked, Ashley.")
    speak("Pull successful, Ashley! It's done.")
    return True


def do_push(folder, log):
    """Push local Spelling Fortune changes to GitHub.

    Pulls first, adds every new and changed file, commits only
    if there is something new, then pushes. If the first push
    is rejected, it pulls again and tries once more.
    Returns True if the push finished, False if it did not.
    If there was nothing new to send, that counts as finished
    and returns True.
    """
    beep_start()
    speak("Starting the push, Ashley.")
    log("Sending Spelling Fortune changes to GitHub, Ashley...")
    if find_git() is None:
        beep_failed()
        msg = ("Git is not installed on this computer, so I cannot "
               "push your changes. Please install Git and try again.")
        log(msg)
        speak("Push did not finish, Ashley, because Git is not installed.")
        return False
    if not is_git_repo(folder):
        beep_failed()
        msg = ("This folder is not a git folder, so I cannot push "
               "from here. Put this file inside the "
               "spelling_test_program folder and try again.")
        log(msg)
        speak("Push did not finish, Ashley, because this folder is "
              "not a git folder.")
        return False
    log("Pulling the latest changes from GitHub first, Ashley, "
        "so the push is not rejected...")
    beep_halfway()
    speak("Pulling the latest changes from GitHub first, Ashley.")
    ok, out = _pull_first(folder, log)
    if not ok:
        beep_failed()
        reason = explain_failure(out)
        log("The pull did not finish, Ashley, so the push cannot "
            "go through yet.")
        log("In plain words: " + reason)
        speak("Push did not finish, Ashley. " + reason)
        return False
    log("Adding every new and changed file, Ashley...")
    speak("Adding your files now, Ashley.")
    run_git(["add", "-A"], folder, log)
    # pull_result.txt must never go to GitHub, even if it was added.
    run_git(["reset", "-q", "pull_result.txt"], folder, log)
    beep_halfway()
    log("Halfway done, Ashley. Your files are added and ready "
        "to send.")
    speak("Halfway done, Ashley. Your files are added.")
    log("Files ready to send:")
    run_git(["diff", "--cached", "--name-only"], folder, log)
    # git diff --cached --quiet: exit 0 means nothing staged,
    # exit 1 means there are changes to send.
    code, _ = run_git(["diff", "--cached", "--quiet"], folder, log)
    if code == 0:
        beep_nothing_new()
        log("Nothing new to push, Ashley. Everything is already "
            "on GitHub.")
        speak("Nothing new to push, Ashley. Everything is already "
              "on GitHub.")
        return True
    log("There are changes to send. Committing them now, Ashley...")
    speak("Committing your changes now, Ashley.")
    code, out = run_git(["commit", "-m", _commit_message()], folder, log)
    if code != 0:
        beep_failed()
        log("The commit did not finish. Please try again.")
        speak("Push did not finish, Ashley, at the commit step.")
        return False
    beep_almost()
    log("Almost done, Ashley. Pushing to GitHub now...")
    speak("Almost done, Ashley. Pushing to GitHub now.")
    code, out = run_git(["push"], folder, log)
    if code != 0:
        log("The first push did not go through, Ashley. Pulling "
            "again and trying once more...")
        speak("The first push did not go through, Ashley. Trying "
              "once more.")
        ok, out2 = _pull_first(folder, log)
        if not ok:
            beep_failed()
            reason = explain_failure(out2)
            log("The push did not finish, Ashley, even after "
                "pulling and trying again.")
            log("In plain words: " + reason)
            speak("Push did not finish, Ashley. " + reason)
            return False
        code, out = run_git(["push"], folder, log)
        if code != 0:
            beep_failed()
            reason = explain_failure(out)
            log("The push did not finish, Ashley, even after "
                "pulling and trying again.")
            log("In plain words: " + reason)
            speak("Push did not finish, Ashley. " + reason)
            return False
    beep_done()
    log("Push successful, Ashley, it's on GitHub.")
    log("Your changes are now on GitHub for Muse to read.")
    speak("Push successful, Ashley, it's on GitHub.")
    return True


# ---------------------------------------------------------------------------
# wxPython window. Real Windows controls (buttons, read-only text box)
# so NVDA can read everything out loud.
# ---------------------------------------------------------------------------

class SyncFrame(wx.Frame):
    """The Sync Tool window: three buttons and a read-only log."""

    def __init__(self, folder):
        super().__init__(
            None,
            title="Spelling Fortune - Sync Tool",
            size=(700, 500),
        )
        self.folder = folder
        self.busy = False

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        title = wx.StaticText(
            panel,
            label="Spelling Fortune - Sync Tool",
        )
        title.SetFont(wx.Font(16, wx.FONTFAMILY_DEFAULT,
                              wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        sizer.Add(title, 0, wx.ALL | wx.ALIGN_CENTER, 10)

        intro = wx.StaticText(
            panel,
            label="Pull the latest update, or push your changes to "
                  "GitHub. No typing needed. Tab moves between the "
                  "buttons, Enter presses the button.",
        )
        intro.SetFont(wx.Font(12, wx.FONTFAMILY_DEFAULT,
                             wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        sizer.Add(intro, 0, wx.ALL, 10)

        self.status = wx.StaticText(panel, label="Ready.")
        self.status.SetFont(wx.Font(12, wx.FONTFAMILY_DEFAULT,
                                    wx.FONTSTYLE_NORMAL,
                                    wx.FONTWEIGHT_BOLD))
        sizer.Add(self.status, 0, wx.ALL, 10)

        # Read-only log: NVDA can read it back at any time,
        # and nothing can be typed into it.
        self.log = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP,
        )
        self.log.SetFont(wx.Font(12, wx.FONTFAMILY_DEFAULT,
                                 wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        sizer.Add(self.log, 1, wx.ALL | wx.EXPAND, 10)

        # & marks the Alt shortcut letter. Pull uses P, Push uses
        # H (in "PusH"), Quit uses Q, so no two buttons share one.
        self.pull_btn = wx.Button(panel, label="&Pull Latest Update")
        self.push_btn = wx.Button(panel, label="Pus&h My Changes")
        self.quit_btn = wx.Button(panel, label="&Quit")
        for btn in (self.pull_btn, self.push_btn, self.quit_btn):
            sizer.Add(btn, 0, wx.ALL | wx.EXPAND, 5)

        self.pull_btn.Bind(wx.EVT_BUTTON, self.on_pull)
        self.push_btn.Bind(wx.EVT_BUTTON, self.on_push)
        self.quit_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())

        panel.SetSizer(sizer)
        self.SetSize((700, 500))
        self.Centre()

        self.log_line("Spelling Fortune - Sync Tool is ready, Ashley.")
        if find_git() is None:
            self.log_line("Git is not installed on this computer. "
                          "The Pull and Push buttons will not work "
                          "until Git is installed.")
            self.pull_btn.Enable(False)
            self.push_btn.Enable(False)
        elif not is_git_repo(folder):
            self.log_line("This folder is not a git folder. Put "
                          "this file inside the "
                          "spelling_test_program folder and open "
                          "it again.")
            self.pull_btn.Enable(False)
            self.push_btn.Enable(False)
        elif not has_remote(folder):
            self.log_line("This folder does not know where to pull "
                          "from yet. It has no remote. Ask Muse to "
                          "help add the remote, then open this "
                          "again.")
        else:
            self.log_line("Ready, Ashley. Pull gets the latest "
                          "update. Push sends your changes to GitHub.")
        self.pull_btn.SetFocus()

    def log_line(self, message):
        """Write one line to the log and the status line."""
        self.log.AppendText(message + "\n")
        self.status.SetLabel(message)

    def _start_job(self, kind):
        """Disable the buttons and run a pull/push in the background."""
        if self.busy:
            return
        self.busy = True
        self.pull_btn.Enable(False)
        self.push_btn.Enable(False)
        if kind == "pull":
            self.log_line("Pulling update, Ashley...")
            worker = do_pull
        else:
            self.log_line("Pushing my changes, Ashley...")
            worker = do_push

        def run():
            folder = self.folder
            # wx.CallAfter runs the log write on the GUI thread,
            # so the window stays responsive while git runs.
            ok = worker(folder, lambda m: wx.CallAfter(self.log_line, m))
            wx.CallAfter(self._job_done, kind, ok)

        threading.Thread(target=run, daemon=True).start()

    def _job_done(self, kind, ok):
        """Re-enable the buttons when a pull or push finishes."""
        self.busy = False
        self.pull_btn.Enable(True)
        self.push_btn.Enable(True)
        if kind == "pull":
            self.log_line("Pull finished, Ashley." if ok
                          else "Pull did not finish, Ashley.")
        else:
            self.log_line("Push finished, Ashley, your changes are "
                          "on GitHub." if ok
                          else "Push did not finish, Ashley.")
        self.pull_btn.SetFocus()

    def on_pull(self, event):
        self._start_job("pull")

    def on_push(self, event):
        self._start_job("push")


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    app = wx.App()
    frame = SyncFrame(folder)
    frame.Show()
    app.MainLoop()


if __name__ == "__main__":
    main()
