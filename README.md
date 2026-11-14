# NVDA-Friendly Spelling Test Program

An accessible spelling test program designed specifically for screen reader users, particularly NVDA. The program features adaptive difficulty levels and tests spelling skills with words ranging from 2nd grade to advanced vocabulary.

**The program is now a wxPython window, not a command-line program.** Run `spelling_test.py` and a window opens. The old command-line version is retired and is kept only in `spelling_test_cli_legacy.py` for reference. It is not run by anything in this repo.

## Features

### ✅ NVDA Compatibility
- Only native wx controls that NVDA can read: radio buttons, buttons, text boxes, and static text. No custom-drawn controls, no image-only buttons.
- Every control has a clear visible label and an accessible name.
- Logical tab order, and focus moves only to the next sensible place: the spelling box at the start of each word, and the Next Word button when a word is finished.
- All feedback is plain text, not colour or sound alone: correct/incorrect, attempts left, word number, difficulty, and score are all written out in words in the feedback area.
- No auto-advancing: the program never moves to the next word on its own.
- **Letter-by-letter spelling** of correct answers, and of words you run out of attempts on, to help you learn.

### 🎯 Adaptive Difficulty Levels
- **Easy (2nd-4th Grade)**: Simple, common words with basic spelling patterns
- **Medium (4th-7th Grade)**: Moderate difficulty with some tricky spellings  
- **Challenging (7th Grade+)**: Advanced vocabulary and complex spellings
- Choose difficulty level for each round
- Mix and match difficulties as you progress

### 📚 Comprehensive Word Lists
- **300+ carefully selected words** across all difficulty levels (361 entries in total)
- **Easy**: 137 words including sight words, basic everyday words, family/school terms
- **Medium**: 109 words including commonly misspelled words and academic vocabulary
- **Challenging**: 115 words including SAT-level vocabulary, scientific terms, and complex spellings
- Randomly selected words for each round to ensure variety

### 🎯 Smart Testing System
- 10 words per round
- Up to 3 attempts per word
- Clear feedback after each attempt
- Round scoring and overall session tracking
- Difficulty level tracking in results

### 🔊 Audio Feedback
- Success chime for correct spellings (generated programmatically)
- Buzzer sound for incorrect attempts (generated programmatically)
- Fallback to system beep if pygame is not available
- All sounds are base64 encoded - no external sound files needed
- Sound is only extra feedback. The result is always written as text as well.

### 💾 Automatic Results Saving
- Detailed results saved to timestamped text files
- Shows each word, your spelling, and whether it was correct
- Tracks attempts used per word and difficulty level used
- Round-by-round breakdown with scores and percentages
- Results are saved when you press Save Results or Quit. The difficulty recorded for each round is the one actually used.

## Files Included

- `spelling_test.py` - Main program (wxPython GUI)
- `spelling_test_cli_legacy.py` - Retired command-line version, for reference only
- `requirements.txt` - Dependencies (wxPython required, pygame optional)
- `install_deps.sh` - Dependency installation script
- `run_spelling_test.bat` - Windows batch file for easy running
- `README.md` - This documentation

## How to Run

### Install first (wxPython is required for the window)
```bash
cd spelling_test_program
pip install -r requirements.txt
```
Or run `./install_deps.sh` on Mac/Linux, which installs wxPython and then pygame if it can.

On Windows, install Python first, then in a command prompt:
```cmd
cd spelling_test_program
pip install -r requirements.txt
```

### Start the program
```bash
python3 spelling_test.py
```

### Windows Users
Double-click `run_spelling_test.bat` or run:
```cmd
cd spelling_test_program
python spelling_test.py
```

## How to Use

The window is used in this order, top to bottom (this is also the Tab order):

1. **Difficulty level** - Choose Easy, Medium, or Challenging with the arrow keys.
2. **Start Round** - Press it to start a round of 10 words.
3. **Word to spell** - The word is shown here as text, so your screen reader can read it.
4. **Hear Word Again** - Press it to move focus to the word so NVDA reads it again. Press Tab once to return to the spelling box.
5. **Your spelling** - Type your spelling here. Focus moves here automatically at the start of each word.
6. **Check Spelling** - Press it, or press Enter in the spelling box, to check your spelling.
7. **Next Word** - Press it after a word is finished (correct, or out of attempts). The program never moves on by itself.
8. **Help** - Writes the help text into the feedback area. Tab to the feedback area to read it.
9. **Save Results** - Saves your results so far to a timestamped text file.
10. **Quit** - Saves your results if you have any, then closes the program.
11. **Feedback and results** - A read-only text area you can Tab to and read at any time. Every result, the attempts left, the score, and the letter-by-letter spelling are written here as text.

## Keyboard

- Tab and Shift+Tab move between controls in order.
- Enter in the spelling box checks your spelling.
- All buttons can be reached and pressed from the keyboard. No mouse is needed.
- Arrow keys change the difficulty choice.

## Accessibility Features

### For NVDA Users
- ✅ Only native wx controls, with visible labels and accessible names
- ✅ Clear text announcements in a focusable, read-only feedback area
- ✅ Logical tab order and sensible focus movement
- ✅ No confusing UI elements, no custom-drawn controls
- ✅ All feedback is text-based, never colour alone
- ✅ No timers that steal focus, no auto-advancing
- ✅ **Letter-by-letter spelling of correct answers**
- ✅ Clear difficulty level descriptions

### What was not verified in this change
This GUI was written and checked on Linux, where wxPython is not installed, so it was **not run live and not tested with NVDA on Windows**. The code compiles, the word lists, sounds, scoring, and results saving were tested headlessly, but NVDA reading order, focus announcements, and the window layout on Windows still need to be checked by running it on Windows with NVDA before it is treated as finished.

## Sample Session

```
Welcome to the NVDA-Friendly Spelling Test Program.

Round 1 started.
Difficulty: Medium (4th-7th Grade): Moderate difficulty with some tricky spellings
You will be tested on 10 words. You have 3 attempts per word.

Word 1 of 10. Difficulty: medium. Type your spelling and press Enter.

Correct! Well done! The word was: beautiful
Letter by letter: B E A U T I F U L
[Chime sound plays]

Word 2 of 10. Difficulty: medium. Type your spelling and press Enter.

Incorrect. You have 2 attempt(s) remaining. Try again.
[Buzzer sound plays]

Incorrect. You have 1 attempt(s) remaining. Try again.
[Buzzer sound plays]

Sorry, you are out of attempts.
The correct spelling is: accommodate
Letter by letter: A C C O M M O D A T E
[Buzzer sound plays]

Round 1 complete.
Difficulty: medium
You got 8 out of 10 words correct. Score: 8/10 (80.0%).
```

## Results File Format

Results are saved with timestamps like `spelling_test_results_20250816_021500.txt`:

```
SPELLING TEST RESULTS
==================================================
Date: 2025-08-16 02:15:00
Total Rounds: 2
Total Words Tested: 20
Total Correct: 16
Overall Score: 16/20 (80.0%)

ROUND 1 - Medium Difficulty
------------------------------
Score: 8/10 (80.0%)

 1. Word: beautiful
    Your spelling: beautiful
    Result: CORRECT
    Attempts used: 1

 2. Word: accommodate
    Your spelling: acommodate
    Result: INCORRECT
    Attempts used: 3

ROUND 2 - Easy Difficulty
------------------------------
Score: 8/10 (80.0%)

 1. Word: cat
    Your spelling: cat
    Result: CORRECT
    Attempts used: 1
```

## Word Difficulty Levels

### Easy (2nd-4th Grade) - 137 Words
**Basic sight words**: the, and, you, that, was, for, are, with, his, they
**Simple everyday words**: cat, dog, run, jump, play, book, tree, car, sun, moon
**Colors and descriptors**: red, blue, big, small, happy, sad, good, bad, hot, cold
**Family and home**: family, mother, father, sister, brother, house, room, door, window
**School basics**: school, teacher, student, book, read, write, learn, study, class, desk

### Medium (4th-7th Grade) - 109 Words
**Common but longer words**: because, before, friend, school, people, water, house
**Tricky spellings**: beautiful, different, important, interesting, necessary, remember
**Academic vocabulary**: beginning, committee, definitely, embarrass, environment, excellent
**Commonly misspelled**: address, believe, calendar, cemetery, definitely, embarrass, foreign
**Practical words**: appreciate, appropriate, circumstances, description, discipline, experience

### Challenging (7th Grade+) - 115 Words
**Advanced vocabulary**: acquaintance, conscientious, entrepreneur, fluorescent, hierarchy
**College prep words**: acknowledgment, bureaucracy, deteriorate, genealogy, idiosyncrasy
**Scientific terms**: algorithm, atmosphere, bacteria, chromosome, democracy, ecosystem
**Complex patterns**: antidisestablishmentarianism, pneumonoultramicroscopicsilicovolcanoconosis
**Professional terms**: anesthesiologist, archaeologist, cardiovascular, dermatologist
**Literary terms**: alliteration, bibliography, characterization, denouement, epitome

## Technical Details

### Sound Generation
- Chime: Pleasant C5 note with harmonics and fade-out
- Buzzer: Low-frequency square wave for clear error indication
- All sounds generated programmatically using mathematical functions
- Base64 encoded WAV data - no external files needed
- Automatic fallback to system beep if pygame unavailable

### NVDA Optimization
- Uses only native wx controls with accessible names
- Clear, descriptive text for all program states
- Consistent layout and interaction patterns throughout
- Logical information hierarchy
- Letter-by-letter spelling for learning reinforcement

### Adaptive Learning
- Choose appropriate difficulty for your skill level
- Progress from easy to challenging at your own pace
- Mix difficulties within a session for varied practice
- Detailed tracking shows improvement over time

## Troubleshooting

### wxPython is not installed
- The program prints an error and tells you to run `pip install wxPython`.
- Install it with `pip install -r requirements.txt`, or run `./install_deps.sh`.

### No Sound Effects
- This is normal if pygame is not installed
- The program uses the system beep as fallback
- All functionality works perfectly without pygame, because every result is also written as text

### Screen Reader Issues
- The program is designed specifically for NVDA
- Should work with other screen readers too
- All output is plain text with clear structure
- If NVDA does not read the feedback automatically, Tab to the "Feedback and results" area to read it

### File Permissions
- Make sure you can write to the program directory
- Results files are saved in the same folder as the program

### Difficulty Selection
- Use the arrow keys on the Difficulty level radio buttons
- You can change difficulty for each round

## Educational Benefits

### For Students
- **Adaptive difficulty** lets you practice at your comfort level
- **Letter-by-letter feedback** helps you learn correct spellings
- **Multiple attempts** reduce frustration while maintaining challenge
- **Progress tracking** shows improvement over time
- **Varied word lists** prevent memorization of test patterns

### For Teachers
- **Three clear difficulty levels** for different grade levels
- **Detailed results** show exactly where students need help
- **Accessible design** works for students with visual impairments
- **Automatic record keeping** with timestamped results

### For Parents
- **Safe, offline program** with no internet requirements
- **Educational focus** on practical, real-world vocabulary
- **Clear progress tracking** to see improvement
- **Encourages independent learning** with clear feedback
- **Works with assistive technology** for inclusive learning

## Recommendation

This program is specifically designed to work well with NVDA and provides an excellent spelling practice experience for screen reader users. The adaptive difficulty system makes it suitable for learners from elementary school through high school and beyond.

**For the best experience:**
1. Start with "easy" difficulty to get comfortable with the interface
2. Use with NVDA or your preferred screen reader
3. Ensure you can hear system sounds (for audio feedback)
4. Have write permissions in the program directory (for saving results)
5. Progress through difficulty levels as your skills improve

**Teaching Tips:**
- Use "easy" for elementary students or beginners
- Use "medium" for middle school or standard practice
- Use "challenging" for high school, SAT prep, or spelling competitions
- Mix difficulties in one session for comprehensive practice
- Review saved results to identify patterns in spelling errors
