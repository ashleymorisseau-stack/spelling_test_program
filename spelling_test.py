#!/usr/bin/env python3
"""
NVDA-Friendly Spelling Test Program -- wxPython GUI version.

This is now the main program. Run it with:
    python3 spelling_test.py
or, on Windows, double-click run_spelling_test.bat.

Screen-reader design (NVDA first):
- Only native wx controls: radio box, buttons, text controls, static text.
  No custom-drawn controls, no image-only buttons, no colour-only feedback.
- Every control has a visible label and an accessible name (SetName).
- Controls are created in logical tab order: difficulty, Start Round,
  word to spell, Hear Word Again, your spelling, Check Spelling,
  Next Word, Help, Save Results, Quit, then the feedback area.
- All feedback is plain text: correct / incorrect, attempts left,
  word number, difficulty and score are all written out in words.
  Colour is never used to mean anything.
- Focus moves only to the next logical place: the spelling field at
  the start of each word, and the Next Word button when a word is
  finished. Focus is never stolen while you are typing, and the
  program never auto-advances to the next word on its own.
- Press Enter in the spelling field to check your spelling.
- Hear Word Again moves focus to the word field so NVDA reads the
  word again. One Tab from there returns to the spelling field.
- Correct spellings are spelled out letter by letter in the feedback
  area, and so are words you run out of attempts on, exactly as the
  old command-line version did in text.

The old command-line version is retired. It is kept for reference only
in spelling_test_cli_legacy.py and is not run by anything in this repo.
"""

import base64
import datetime
import io
import math
import os
import random
import struct
import sys

try:
    import wx
except ImportError:
    print("Error: wxPython is not installed.", file=sys.stderr)
    print("Install it with: pip install wxPython", file=sys.stderr)
    print("Or run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

# Try to import pygame for sound, fallback to system beep if not available.
# The original CLI caught only ImportError; here a failed mixer init is
# also caught, so a broken audio setup cannot stop the program starting.
try:
    import pygame
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    SOUND_AVAILABLE = True
except Exception:
    SOUND_AVAILABLE = False


class SpellingTest:
    """Word lists, sound generation, scoring and results saving.

    This holds the same words, difficulty levels, round size, attempt
    limit, sounds and results-file format as the original CLI version.
    It does no input or output of its own; the GUI frame drives it.
    """

    def __init__(self):
        # Easy Level - 2nd-4th Grade words (shorter, common words)
        self.easy_words = [
            # Basic sight words and common words
            "the", "and", "you", "that", "was", "for", "are", "with", "his", "they",
            "at", "be", "this", "have", "from", "or", "one", "had", "by", "word",
            "but", "not", "what", "all", "were", "we", "when", "your", "can", "said",
            
            # Simple everyday words
            "cat", "dog", "run", "jump", "play", "book", "tree", "car", "sun", "moon",
            "red", "blue", "big", "small", "happy", "sad", "good", "bad", "hot", "cold",
            "eat", "drink", "walk", "talk", "look", "see", "hear", "feel", "think", "know",
            
            # Common 3-4 letter words
            "home", "work", "time", "year", "day", "way", "man", "new", "old", "see",
            "him", "two", "how", "its", "who", "oil", "sit", "set", "run", "eat",
            "far", "sea", "eye", "try", "ask", "use", "her", "our", "out", "now",
            
            # Basic school words
            "school", "teacher", "student", "book", "read", "write", "learn", "study",
            "class", "desk", "chair", "paper", "pencil", "pen", "color", "draw",
            "math", "add", "count", "number", "letter", "word", "story", "picture",
            
            # Family and home words
            "family", "mother", "father", "sister", "brother", "baby", "child",
            "house", "room", "door", "window", "bed", "table", "food", "water",
            "milk", "bread", "apple", "cake", "toy", "game", "friend", "party"
        ]

        # Medium Level - 4th-7th Grade words (moderate difficulty)
        self.medium_words = [
            # Common but longer words
            "because", "before", "friend", "school", "people", "water", "house",
            "family", "mother", "father", "sister", "brother", "teacher", "student",
            "animal", "picture", "number", "letter", "question", "answer", "problem",
            
            # Frequently used words with tricky spellings
            "beautiful", "different", "important", "interesting", "necessary",
            "remember", "separate", "surprise", "together", "trouble", "through",
            "business", "calendar", "chocolate", "daughter", "elephant", "enough",
            "favorite", "grammar", "hospital", "kitchen", "library", "minute",
            
            # Academic and practical words
            "beginning", "committee", "definitely", "embarrass", "environment",
            "excellent", "government", "immediately", "independent", "knowledge",
            "language", "restaurant", "secretary", "temperature", "vacation",
            "exercise", "medicine", "science", "history", "geography", "receive",
            
            # Words with common spelling patterns
            "appreciate", "appropriate", "circumstances", "description", "discipline",
            "experience", "guarantee", "intelligence", "opportunity", "recommend",
            "significance", "thoroughly", "achievement", "maintenance", "privilege",
            "correspondence", "responsibility", "neighborhood", "celebration", "organization",
            
            # Commonly misspelled words
            "address", "believe", "calendar", "cemetery", "definitely", "embarrass",
            "foreign", "grammar", "height", "jewelry", "knowledge", "library",
            "maintenance", "necessary", "occasion", "privilege", "receive", "separate",
            "tomorrow", "until", "vacuum", "weather", "weird", "writing"
        ]

        # Challenging Level - 7th Grade+ and advanced words
        self.challenging_words = [
            # Advanced vocabulary
            "acquaintance", "conscientious", "entrepreneur", "fluorescent", "hierarchy",
            "mischievous", "occurrence", "parallel", "questionnaire", "reconnaissance",
            "silhouette", "accommodate", "appreciate", "cemetery", "conscience",
            "definitely", "embarrass", "foreign", "guarantee", "harass", "liaison",
            
            # College prep and SAT words
            "acknowledgment", "bureaucracy", "deteriorate", "genealogy", "idiosyncrasy",
            "kaleidoscope", "labyrinth", "nauseous", "onomatopoeia", "pharmaceutical",
            "quarantine", "tyrannical", "millennium", "lieutenant", "perseverance",
            "renaissance", "surveillance", "temperamental", "unprecedented", "vicarious",
            
            # Scientific and technical terms
            "algorithm", "atmosphere", "bacteria", "chromosome", "democracy",
            "ecosystem", "frequency", "hypothesis", "infrastructure", "metabolism",
            "phenomenon", "psychology", "statistics", "technology", "vocabulary",
            
            # Advanced academic words
            "abbreviation", "bibliography", "characteristic", "discrimination", "exaggerate",
            "fascination", "generalization", "humanitarian", "interpretation", "justification",
            "kindergarten", "longitudinal", "mathematician", "negotiation", "optimization",
            "pronunciation", "qualification", "rehabilitation", "sophisticated", "transformation",
            
            # Complex spelling patterns
            "antidisestablishmentarianism", "pneumonoultramicroscopicsilicovolcanoconosis",
            "floccinaucinihilipilification", "hippopotomonstrosesquippedaliophobia",
            "supercalifragilisticexpialidocious", "pseudopseudohypoparathyroidism",
            "thyroparathyroidectomized", "spectrophotofluorometrically",
            
            # Professional and academic terms
            "anesthesiologist", "archaeologist", "cardiovascular", "dermatologist",
            "electroencephalogram", "gastroenterologist", "immunodeficiency", "neuropsychologist",
            "ophthalmologist", "otorhinolaryngologist", "pharmacokinetics", "radiologist",
            "rheumatologist", "stethoscope", "thermodynamics", "ultrasonography",
            
            # Literary and cultural words
            "alliteration", "bibliography", "characterization", "denouement", "epitome",
            "figurative", "hyperbole", "imagery", "juxtaposition", "metaphor",
            "onomatopoeia", "personification", "rhetoric", "symbolism", "vernacular"
        ]

        self.current_round = 1
        self.round_words = []
        self.round_results = []
        self.session_results = []
        # One entry per completed round, in order, so saved results can
        # record the difficulty actually used. The CLI guessed this from
        # the first word, which was unreliable because some words appear
        # in more than one list.
        self.round_difficulties = []
        self.words_per_round = 10
        self.current_difficulty = "medium"

        # Difficulty level descriptions
        self.difficulty_info = {
            "easy": "Easy (2nd-4th Grade): Simple, common words with basic spelling patterns",
            "medium": "Medium (4th-7th Grade): Moderate difficulty with some tricky spellings",
            "challenging": "Challenging (7th Grade+): Advanced vocabulary and complex spellings",
        }

        # Generate sound effects as base64 encoded WAV data
        self.success_sound = self.generate_chime()
        self.failure_sound = self.generate_buzzer()

    def generate_chime(self):
        """Generate a pleasant chime sound as base64 encoded WAV."""
        sample_rate = 22050
        duration = 0.5
        frequency = 523.25  # C5 note

        samples = []
        for i in range(int(sample_rate * duration)):
            t = float(i) / sample_rate
            # Create a pleasant chime with fade out
            amplitude = 0.3 * (1 - t / duration)  # Fade out
            sample = int(amplitude * 32767 * (
                0.5 * math.sin(2 * math.pi * frequency * t) +
                0.3 * math.sin(2 * math.pi * frequency * 2 * t) +
                0.2 * math.sin(2 * math.pi * frequency * 3 * t)
            ))
            samples.append(sample)

        return self.samples_to_base64_wav(samples, sample_rate)

    def generate_buzzer(self):
        """Generate a buzzer sound as base64 encoded WAV."""
        sample_rate = 22050
        duration = 0.3
        frequency = 200  # Low frequency for buzzer

        samples = []
        for i in range(int(sample_rate * duration)):
            t = float(i) / sample_rate
            # Square wave with some harmonics
            sample = int(0.3 * 32767 * (
                1 if (t * frequency) % 1 < 0.5 else -1
            ))
            samples.append(sample)

        return self.samples_to_base64_wav(samples, sample_rate)

    def samples_to_base64_wav(self, samples, sample_rate):
        """Convert audio samples to base64 encoded WAV data."""
        # Create WAV file in memory
        buffer = io.BytesIO()

        # WAV header
        buffer.write(b"RIFF")
        buffer.write(struct.pack("<I", 36 + len(samples) * 2))
        buffer.write(b"WAVE")
        buffer.write(b"fmt ")
        buffer.write(struct.pack("<I", 16))  # PCM format chunk size
        buffer.write(struct.pack("<H", 1))   # PCM format
        buffer.write(struct.pack("<H", 1))   # Mono
        buffer.write(struct.pack("<I", sample_rate))
        buffer.write(struct.pack("<I", sample_rate * 2))  # Byte rate
        buffer.write(struct.pack("<H", 2))   # Block align
        buffer.write(struct.pack("<H", 16))  # Bits per sample
        buffer.write(b"data")
        buffer.write(struct.pack("<I", len(samples) * 2))

        # Audio data
        for sample in samples:
            buffer.write(struct.pack("<h", sample))

        # Convert to base64
        buffer.seek(0)
        wav_data = buffer.read()
        return base64.b64encode(wav_data).decode("ascii")

    def play_sound(self, sound_data):
        """Play sound from base64 encoded WAV data, or beep as fallback."""
        if not SOUND_AVAILABLE:
            # Fallback to system beep. Sound is only ever extra feedback;
            # the same result is always written as text as well.
            wx.Bell()
            return

        try:
            wav_data = base64.b64decode(sound_data)
            sound_buffer = io.BytesIO(wav_data)
            sound = pygame.mixer.Sound(sound_buffer)
            sound.play()
        except Exception:
            wx.Bell()

    def get_round_words(self):
        """Select random words for the current round based on difficulty."""
        if self.current_difficulty == "easy":
            word_list = self.easy_words
        elif self.current_difficulty == "medium":
            word_list = self.medium_words
        elif self.current_difficulty == "challenging":
            word_list = self.challenging_words
        else:
            # Default to medium if no difficulty set
            word_list = self.medium_words
            self.current_difficulty = "medium"

        self.round_words = random.sample(
            word_list, min(self.words_per_round, len(word_list))
        )
        self.round_results = []

    @staticmethod
    def spell_out_word(word):
        """Return a word with spaces between each letter, for clarity."""
        return " ".join(word.upper())

    def save_results(self):
        """Save test results to a timestamped text file.

        Same file name and layout as the CLI version, except the
        difficulty recorded for each round is the one actually used,
        instead of being guessed from the first word in the round.
        Returns the file path, or None if saving failed.
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"spelling_test_results_{timestamp}.txt"
        filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("SPELLING TEST RESULTS\n")
                f.write("=" * 50 + "\n")
                f.write(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Rounds: {self.current_round}\n")
                f.write(f"Total Words Tested: {len(self.session_results)}\n")

                correct_total = sum(
                    1 for result in self.session_results if result["correct"]
                )
                if self.session_results:
                    f.write(f"Total Correct: {correct_total}\n")
                    f.write(
                        f"Overall Score: {correct_total}/{len(self.session_results)} "
                        f"({(correct_total / len(self.session_results)) * 100:.1f}%)\n\n"
                    )
                else:
                    f.write("Total Correct: 0\n")
                    f.write("Overall Score: 0/0\n\n")

                # Group results by round
                round_num = 1
                for i in range(0, len(self.session_results), self.words_per_round):
                    round_results = self.session_results[
                        i:i + self.words_per_round
                    ]
                    round_correct = sum(
                        1 for result in round_results if result["correct"]
                    )

                    if round_num - 1 < len(self.round_difficulties):
                        difficulty = self.round_difficulties[round_num - 1].capitalize()
                    else:
                        difficulty = "Unknown"

                    f.write(f"ROUND {round_num} - {difficulty} Difficulty\n")
                    f.write("-" * 30 + "\n")
                    if round_results:
                        f.write(
                            f"Score: {round_correct}/{len(round_results)} "
                            f"({(round_correct / len(round_results)) * 100:.1f}%)\n\n"
                        )

                    for j, result in enumerate(round_results, 1):
                        status = "CORRECT" if result["correct"] else "INCORRECT"
                        f.write(f"{j:2d}. Word: {result['word']}\n")
                        f.write(f"    Your spelling: {result['user_spelling']}\n")
                        f.write(f"    Result: {status}\n")
                        f.write(f"    Attempts used: {result['attempts']}\n\n")

                    round_num += 1

            return filepath

        except Exception:
            return None


HELP_TEXT = """SPELLING TEST PROGRAM HELP

How to use:
- Choose your difficulty level, then press Start Round.
- The word to spell is shown in the "Word to spell" box. Press
  Hear Word Again to have your screen reader read it again.
- Type your spelling in the "Your spelling" box and press Enter,
  or press Check Spelling.
- You have up to 3 attempts per word.
- Complete 10 words per round.
- After a word is finished, press Next Word.
- After a round, choose a difficulty again and press Start Round
  for the next round, or press Save Results or Quit to save.

Difficulty Levels:
- Easy: 2nd-4th Grade words (simple, common words)
- Medium: 4th-7th Grade words (moderate difficulty)
- Challenging: 7th Grade+ words (advanced vocabulary)

Sounds:
- Chime sound means correct spelling.
- Buzzer sound means incorrect spelling.
- Sound is only extra feedback. The result is always written as
  text in the feedback area as well. If pygame is not installed,
  the program uses the system beep instead.

Keyboard:
- Tab and Shift+Tab move between controls in order.
- Enter in the spelling box checks your spelling.
- All buttons can be reached and pressed from the keyboard.
- No mouse is needed.

The program is designed to work with NVDA and other screen readers.
All important information is announced as text.
"""


class SpellingTestFrame(wx.Frame):
    """The single main window. One window, one flow, no pop-up panels."""

    def __init__(self):
        super().__init__(
            parent=None,
            title="Spelling Test Program - NVDA Friendly",
            size=(640, 620),
        )
        self.SetName("Spelling Test Program window")

        self.test = SpellingTest()
        self.current_word_index = 0
        self.current_word = ""
        self.attempts_used = 0
        self.max_attempts = 3
        self.round_active = False
        self.word_finished = False

        panel = wx.Panel(self)
        panel.SetName("Spelling Test main panel")
        sizer = wx.BoxSizer(wx.VERTICAL)

        # --- Welcome / instructions (plain text, read by NVDA) ---
        intro = wx.StaticText(
            panel,
            label="Welcome to the NVDA-Friendly Spelling Test Program. "
                  "Choose a difficulty, press Start Round, then spell "
                  "each word. You have 3 attempts per word, 10 words per round.",
        )
        intro.Wrap(600)
        intro.SetName("Welcome message")
        sizer.Add(intro, 0, wx.ALL | wx.EXPAND, 8)

        # --- Difficulty: native radio box, in tab order first ---
        self.difficulty_box = wx.RadioBox(
            panel,
            label="Difficulty level",
            choices=[
                "Easy - 2nd to 4th grade",
                "Medium - 4th to 7th grade",
                "Challenging - 7th grade and above",
            ],
            majorDimension=1,
            style=wx.RA_SPECIFY_ROWS,
        )
        self.difficulty_box.SetName("Difficulty level")
        # Medium matches the CLI default when no difficulty was set.
        self.difficulty_box.SetSelection(1)
        self.difficulty_box.Bind(wx.EVT_RADIOBOX, self.on_difficulty_changed)
        sizer.Add(self.difficulty_box, 0, wx.ALL | wx.EXPAND, 8)

        self.difficulty_text = wx.StaticText(panel, label="")
        self.difficulty_text.SetName("Difficulty description")
        self.update_difficulty_text()
        sizer.Add(self.difficulty_text, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        # --- Start Round ---
        self.start_button = wx.Button(panel, label="&Start Round")
        self.start_button.SetName("Start Round")
        self.start_button.SetToolTip(
            "Start a new round of 10 words at the chosen difficulty."
        )
        self.start_button.Bind(wx.EVT_BUTTON, self.on_start_round)
        sizer.Add(self.start_button, 0, wx.ALL, 8)

        # --- Progress / score: plain text only, never colour alone ---
        self.status_label = wx.StaticText(
            panel, label="No round started yet. Score: 0 correct out of 0 words."
        )
        self.status_label.SetName("Round progress and score")
        sizer.Add(self.status_label, 0, wx.ALL, 8)

        # --- Word to spell (read-only text, so NVDA can read it) ---
        word_label = wx.StaticText(panel, label="Word to spell:")
        word_label.SetName("Word to spell label")
        sizer.Add(word_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        self.word_ctrl = wx.TextCtrl(
            panel, style=wx.TE_READONLY
        )
        self.word_ctrl.SetName("Word to spell")
        self.word_ctrl.SetValue("")
        sizer.Add(self.word_ctrl, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, 8)

        self.hear_button = wx.Button(panel, label="&Hear Word Again")
        self.hear_button.SetName("Hear Word Again")
        self.hear_button.SetToolTip(
            "Move focus to the word so your screen reader reads it again. "
            "Press Tab once to return to the spelling box."
        )
        self.hear_button.Bind(wx.EVT_BUTTON, self.on_hear_word)
        sizer.Add(self.hear_button, 0, wx.ALL, 8)
        self.hear_button.Disable()

        # --- Your spelling ---
        spelling_label = wx.StaticText(panel, label="Your spelling:")
        spelling_label.SetName("Your spelling label")
        sizer.Add(spelling_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        self.spelling_ctrl = wx.TextCtrl(
            panel, style=wx.TE_PROCESS_ENTER
        )
        self.spelling_ctrl.SetName("Your spelling")
        self.spelling_ctrl.Bind(wx.EVT_TEXT_ENTER, self.on_check_spelling)
        sizer.Add(self.spelling_ctrl, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, 8)
        self.spelling_ctrl.Disable()

        # --- Check / Next ---
        self.check_button = wx.Button(panel, label="&Check Spelling")
        self.check_button.SetName("Check Spelling")
        self.check_button.SetToolTip(
            "Check the spelling you typed. You can also press Enter."
        )
        self.check_button.Bind(wx.EVT_BUTTON, self.on_check_spelling)
        # No SetDefault() here on purpose: Enter is handled only by
        # TE_PROCESS_ENTER on the spelling field, so one Enter press
        # can never check the same spelling twice.
        sizer.Add(self.check_button, 0, wx.ALL, 8)
        self.check_button.Disable()

        self.next_button = wx.Button(panel, label="&Next Word")
        self.next_button.SetName("Next Word")
        self.next_button.SetToolTip(
            "Go to the next word. The program never moves on by itself."
        )
        self.next_button.Bind(wx.EVT_BUTTON, self.on_next_word)
        sizer.Add(self.next_button, 0, wx.ALL, 8)
        self.next_button.Disable()

        # --- Help / Save / Quit ---
        self.help_button = wx.Button(panel, label="&Help")
        self.help_button.SetName("Help")
        self.help_button.Bind(wx.EVT_BUTTON, self.on_help)
        sizer.Add(self.help_button, 0, wx.ALL, 8)

        self.save_button = wx.Button(panel, label="&Save Results")
        self.save_button.SetName("Save Results")
        self.save_button.SetToolTip(
            "Save your results so far to a timestamped text file."
        )
        self.save_button.Bind(wx.EVT_BUTTON, self.on_save_results)
        sizer.Add(self.save_button, 0, wx.ALL, 8)
        self.save_button.Disable()

        self.quit_button = wx.Button(panel, label="&Quit")
        self.quit_button.SetName("Quit")
        self.quit_button.SetToolTip(
            "Save your results if you have any, then close the program."
        )
        self.quit_button.Bind(wx.EVT_BUTTON, self.on_quit)
        sizer.Add(self.quit_button, 0, wx.ALL, 8)

        # --- Feedback: focusable, read-only, plain text ---
        feedback_label = wx.StaticText(panel, label="Feedback and results:")
        feedback_label.SetName("Feedback and results label")
        sizer.Add(feedback_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        self.feedback_ctrl = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP,
        )
        self.feedback_ctrl.SetName("Feedback and results")
        self.feedback_ctrl.SetValue(
            "No round started yet. Choose a difficulty and press Start Round."
        )
        sizer.Add(self.feedback_ctrl, 1, wx.ALL | wx.EXPAND, 8)

        panel.SetSizer(sizer)
        self.Centre()
        self.set_feedback(
            "Welcome to the NVDA-Friendly Spelling Test Program.\n"
            "Choose a difficulty and press Start Round."
        )
        self.update_status_label()

    # ---------- helpers ----------

    def difficulty_key(self):
        return ["easy", "medium", "challenging"][
            self.difficulty_box.GetSelection()
        ]

    def update_difficulty_text(self):
        key = self.difficulty_key()
        self.difficulty_text.SetLabel(self.test.difficulty_info[key])

    def on_difficulty_changed(self, event):
        self.update_difficulty_text()
        event.Skip()

    def set_feedback(self, message):
        """Replace the feedback text. Plain text only, no colour."""
        self.feedback_ctrl.SetValue(message)

    def append_feedback(self, message):
        current = self.feedback_ctrl.GetValue()
        if current:
            self.feedback_ctrl.SetValue(current + "\n\n" + message)
        else:
            self.feedback_ctrl.SetValue(message)

    def update_status_label(self):
        total = len(self.test.session_results) + len(self.test.round_results)
        # Count correct so far in this session, including the round in progress.
        correct = sum(
            1 for r in self.test.session_results if r["correct"]
        ) + sum(1 for r in self.test.round_results if r["correct"])
        if self.round_active:
            word_no = self.current_word_index + 1
            text = (
                f"Round {self.test.current_round}. "
                f"Difficulty: {self.test.current_difficulty}. "
                f"Word {word_no} of {self.test.words_per_round}. "
                f"Attempts used for this word: {self.attempts_used} of {self.max_attempts}. "
                f"Score so far: {correct} correct out of {total} words."
            )
        else:
            text = (
                f"No round in progress. "
                f"Score so far: {correct} correct out of {total} words."
            )
        self.status_label.SetLabel(text)

    # ---------- round flow ----------

    def on_start_round(self, event):
        self.test.current_difficulty = self.difficulty_key()
        self.test.get_round_words()
        self.round_active = True
        self.word_finished = False
        self.current_word_index = 0
        self.save_button.Disable()

        self.difficulty_box.Disable()
        self.start_button.Disable()
        self.hear_button.Enable()
        self.spelling_ctrl.Enable()
        self.check_button.Enable()
        self.next_button.Disable()

        self.set_feedback(
            f"Round {self.test.current_round} started.\n"
            f"Difficulty: {self.test.difficulty_info[self.test.current_difficulty]}\n"
            f"You will be tested on {self.test.words_per_round} words. "
            f"You have {self.max_attempts} attempts per word."
        )
        self.present_word()

    def present_word(self):
        self.current_word = self.test.round_words[self.current_word_index]
        self.attempts_used = 0
        self.word_finished = False
        self.word_ctrl.SetValue(self.current_word)
        self.spelling_ctrl.SetValue("")
        self.check_button.Enable()
        self.next_button.Disable()
        self.update_status_label()
        self.append_feedback(
            f"Word {self.current_word_index + 1} of {self.test.words_per_round}. "
            f"Difficulty: {self.test.current_difficulty}. "
            f"Type your spelling and press Enter."
        )
        # Sensible focus only: the spelling field, ready to type.
        self.spelling_ctrl.SetFocus()

    def on_hear_word(self, event):
        # Move focus to the word field so NVDA reads it again.
        # Tab once from there returns to the spelling field.
        if self.current_word:
            self.word_ctrl.SetFocus()
            self.word_ctrl.SelectAll()

    def on_check_spelling(self, event):
        if not self.round_active or self.word_finished:
            return
        user_spelling = self.spelling_ctrl.GetValue().strip().lower()
        if not user_spelling:
            self.set_feedback(
                "Please type your spelling first, then press Enter "
                "or press Check Spelling."
            )
            self.spelling_ctrl.SetFocus()
            return

        self.attempts_used += 1
        word = self.current_word

        if user_spelling == word.lower():
            self.test.play_sound(self.test.success_sound)
            result = {
                "word": word,
                "user_spelling": user_spelling,
                "correct": True,
                "attempts": self.attempts_used,
            }
            self.test.round_results.append(result)
            self.word_finished = True
            self.check_button.Disable()
            self.next_button.Enable()
            self.append_feedback(
                f"Correct! Well done! The word was: {word}\n"
                f"Letter by letter: {self.test.spell_out_word(word)}"
            )
            self.update_status_label()
            # Next logical place: Next Word.
            self.next_button.SetFocus()
            return

        # Incorrect spelling.
        self.test.play_sound(self.test.failure_sound)
        if self.attempts_used < self.max_attempts:
            remaining = self.max_attempts - self.attempts_used
            self.append_feedback(
                f"Incorrect. You have {remaining} attempt(s) remaining. "
                f"Try again."
            )
            self.update_status_label()
            # Stay in the spelling field, with the old spelling selected
            # so it can be typed over straight away.
            self.spelling_ctrl.SelectAll()
            self.spelling_ctrl.SetFocus()
        else:
            result = {
                "word": word,
                "user_spelling": user_spelling,
                "correct": False,
                "attempts": self.attempts_used,
            }
            self.test.round_results.append(result)
            self.word_finished = True
            self.check_button.Disable()
            self.next_button.Enable()
            self.append_feedback(
                "Sorry, you are out of attempts.\n"
                f"The correct spelling is: {word}\n"
                f"Letter by letter: {self.test.spell_out_word(word)}"
            )
            self.update_status_label()
            self.next_button.SetFocus()

    def on_next_word(self, event):
        if not self.round_active:
            return
        self.current_word_index += 1
        if self.current_word_index < len(self.test.round_words):
            self.present_word()
        else:
            self.finish_round()

    def finish_round(self):
        correct_count = sum(
            1 for result in self.test.round_results if result["correct"]
        )
        total = len(self.test.round_results)
        percent = (correct_count / total * 100) if total else 0.0
        self.test.session_results.extend(self.test.round_results)
        self.test.round_difficulties.append(self.test.current_difficulty)
        self.test.round_results = []
        self.round_active = False

        self.append_feedback(
            f"Round {self.test.current_round} complete.\n"
            f"Difficulty: {self.test.current_difficulty}\n"
            f"You got {correct_count} out of {total} words correct. "
            f"Score: {correct_count}/{total} ({percent:.1f} percent)."
        )
        self.test.current_round += 1
        self.word_ctrl.SetValue("")
        self.spelling_ctrl.SetValue("")
        self.spelling_ctrl.Disable()
        self.check_button.Disable()
        self.next_button.Disable()
        self.hear_button.Disable()
        self.difficulty_box.Enable()
        self.start_button.Enable()
        self.save_button.Enable()
        self.update_status_label()
        # Next logical place: choose the next round's difficulty,
        # or press Start Round again.
        self.start_button.SetFocus()

    # ---------- help / save / quit ----------

    def on_help(self, event):
        # Help is written into the feedback area (no modal pop-up to
        # trap focus). Tab to the feedback area to read it in full.
        self.set_feedback(HELP_TEXT)

    def on_save_results(self, event):
        if not self.test.session_results and not self.test.round_results:
            self.set_feedback("There are no results to save yet.")
            return
        # If a round is in progress, include its words so far as well.
        saved_session = list(self.test.session_results)
        saved_rounds = list(self.test.round_difficulties)
        if self.test.round_results:
            self.test.session_results.extend(self.test.round_results)
            self.test.round_difficulties.append(self.test.current_difficulty)
        filepath = self.test.save_results()
        # Restore the in-memory lists exactly as they were, so saving
        # mid-round does not double-count the round later.
        self.test.session_results = saved_session
        self.test.round_difficulties = saved_rounds
        if filepath:
            self.set_feedback(f"Results saved to: {os.path.basename(filepath)}")
        else:
            self.set_feedback(
                "Error saving results. Check that you can write to the "
                "program folder, then try Save Results again."
            )

    def on_quit(self, event):
        if self.test.round_results:
            self.test.session_results.extend(self.test.round_results)
            self.test.round_difficulties.append(self.test.current_difficulty)
            self.test.round_results = []
        if self.test.session_results:
            filepath = self.test.save_results()
            if filepath:
                wx.MessageBox(
                    f"Results saved to:\n{os.path.basename(filepath)}\n\n"
                    "Thank you for using the Spelling Test Program!",
                    "Results saved",
                    wx.OK | wx.ICON_INFORMATION,
                )
            else:
                wx.MessageBox(
                    "Results could not be saved. Check that you can write "
                    "to the program folder.\n\n"
                    "Thank you for using the Spelling Test Program!",
                    "Results not saved",
                    wx.OK | wx.ICON_INFORMATION,
                )
        self.Close(True)


def main():
    app = wx.App(False)
    frame = SpellingTestFrame()
    frame.Show(True)
    app.MainLoop()


if __name__ == "__main__":
    main()
