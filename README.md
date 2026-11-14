# NVDA-Friendly Spelling Test Program

An accessible spelling test program designed specifically for screen reader users, particularly NVDA. The program features adaptive difficulty levels and tests spelling skills with words ranging from 2nd grade to advanced vocabulary.

## Features

### ✅ NVDA Compatibility
- Clear, structured text output perfect for screen readers
- Logical flow with proper pauses and announcements
- No complex UI elements that might confuse screen readers
- All important information is announced clearly
- **Letter-by-letter spelling** for correct answers to help users learn

### 🎯 Adaptive Difficulty Levels
- **Easy (2nd-4th Grade)**: Simple, common words with basic spelling patterns
- **Medium (4th-7th Grade)**: Moderate difficulty with some tricky spellings  
- **Challenging (7th Grade+)**: Advanced vocabulary and complex spellings
- Choose difficulty level for each round
- Mix and match difficulties as you progress

### 📚 Comprehensive Word Lists
- **300+ carefully selected words** across all difficulty levels
- **Easy**: ~100 words including sight words, basic everyday words, family/school terms
- **Medium**: ~100 words including commonly misspelled words and academic vocabulary
- **Challenging**: ~150+ words including SAT-level vocabulary, scientific terms, and complex spellings
- Randomly selected words for each round to ensure variety

### 🎯 Smart Testing System
- 10 words per round (adjustable based on available words)
- Up to 3 attempts per word
- Clear feedback after each attempt
- Round scoring and overall session tracking
- Difficulty level tracking in results

### 🔊 Audio Feedback
- Success chime for correct spellings (generated programmatically)
- Buzzer sound for incorrect attempts (generated programmatically)
- Fallback to system beep if pygame is not available
- All sounds are base64 encoded - no external sound files needed

### 💾 Automatic Results Saving
- Detailed results saved to timestamped text files
- Shows each word, your spelling, and whether it was correct
- Tracks attempts used per word and difficulty level used
- Round-by-round breakdown with scores and percentages

## Files Included

- `spelling_test.py` - Main program
- `requirements.txt` - Optional dependencies
- `install_deps.sh` - Dependency installation script
- `run_spelling_test.bat` - Windows batch file for easy running
- `README.md` - This documentation

## How to Run

### Quick Start (No Installation Required)
```bash
cd spelling_test_program
python3 spelling_test.py
```

The program works immediately without any dependencies! It will use system beep for sound effects.

### With Sound Effects (Optional)
If you want the generated chime and buzzer sounds:

```bash
cd spelling_test_program
./install_deps.sh
python3 spelling_test.py
```

Or manually install pygame:
```bash
pip3 install pygame
```

### Windows Users
Double-click `run_spelling_test.bat` or run:
```cmd
cd spelling_test_program
python spelling_test.py
```

## How to Use

1. **Start the Program**: Run `python3 spelling_test.py`
2. **Choose Difficulty**: Select easy, medium, or challenging for each round
3. **Begin Testing**: Press Enter to start the round
4. **Spell Words**: Listen to each word and type your spelling
5. **Get Feedback**: Hear success chimes or error buzzers
6. **Learn from Mistakes**: Incorrect words are spelled out letter-by-letter
7. **Complete Rounds**: Finish 10 words per round
8. **View Results**: Automatic scoring after each round
9. **Save Results**: Results automatically saved to text files

## Commands

### During Difficulty Selection:
- **'easy'** or **'e'** - Select easy difficulty
- **'medium'**, **'med'**, or **'m'** - Select medium difficulty  
- **'challenging'**, **'challenge'**, **'hard'**, **'c'**, or **'h'** - Select challenging difficulty
- **'quit'** - Exit the program

### During the Program:
- **Type your spelling** - Normal spelling input
- **'quit'** - Exit the program at any time
- **'help'** - Show help information
- **'start'** - Begin a new round
- **'y'** or **'yes'** - Continue to next round
- **'n'** or **'no'** - End session and save results

## Accessibility Features

### Perfect for NVDA Users
- ✅ Clear text announcements
- ✅ Logical information flow
- ✅ No confusing UI elements
- ✅ Proper spacing for screen reader pauses
- ✅ All feedback is text-based
- ✅ Simple command interface
- ✅ **Letter-by-letter spelling of correct answers**
- ✅ Clear difficulty level descriptions

### Keyboard-Only Operation
- ✅ No mouse required
- ✅ Simple text input
- ✅ Clear command structure
- ✅ Consistent interaction patterns
- ✅ Flexible command input (multiple ways to select options)

## Sample Session

```
Welcome to the NVDA-Friendly Spelling Test Program!

=== ROUND 1 ===

=== DIFFICULTY SELECTION ===
Choose your difficulty level:

EASY: Easy (2nd-4th Grade): Simple, common words with basic spelling patterns
MEDIUM: Medium (4th-7th Grade): Moderate difficulty with some tricky spellings
CHALLENGING: Challenging (7th Grade+): Advanced vocabulary and complex spellings

Enter difficulty (easy/medium/challenging): medium
Selected: Medium (4th-7th Grade): Moderate difficulty with some tricky spellings

You will be tested on 10 medium words.

Word 1 of 10
Please spell the word: beautiful

Your spelling: beautiful
Correct! Well done!
[Chime sound plays]

Word 2 of 10
Please spell the word: accommodate

Your spelling: accomodate
Incorrect. You have 2 attempt(s) remaining.
[Buzzer sound plays]

Attempt 2 of 3. Your spelling: acomodate
Incorrect. You have 1 attempt(s) remaining.
[Buzzer sound plays]

Attempt 3 of 3. Your spelling: acommodate
Sorry, you're out of attempts.
The correct spelling is: accommodate
Letter by letter: A C C O M M O D A T E
[Buzzer sound plays]

=== ROUND 1 COMPLETE ===
Difficulty: MEDIUM
You got 8 out of 10 words correct!
Score: 8/10 (80.0%)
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

### Easy (2nd-4th Grade) - ~100 Words
**Basic sight words**: the, and, you, that, was, for, are, with, his, they
**Simple everyday words**: cat, dog, run, jump, play, book, tree, car, sun, moon
**Colors and descriptors**: red, blue, big, small, happy, sad, good, bad, hot, cold
**Family and home**: family, mother, father, sister, brother, house, room, door, window
**School basics**: school, teacher, student, book, read, write, learn, study, class, desk

### Medium (4th-7th Grade) - ~100 Words
**Common but longer words**: because, before, friend, school, people, water, house
**Tricky spellings**: beautiful, different, important, interesting, necessary, remember
**Academic vocabulary**: beginning, committee, definitely, embarrass, environment, excellent
**Commonly misspelled**: address, believe, calendar, cemetery, definitely, embarrass, foreign
**Practical words**: appreciate, appropriate, circumstances, description, discipline, experience

### Challenging (7th Grade+) - ~150+ Words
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
- Uses `print()` statements with proper spacing
- Avoids complex formatting that might confuse screen readers
- Clear, descriptive text for all program states
- Consistent command structure throughout
- Logical information hierarchy
- Letter-by-letter spelling for learning reinforcement

### Adaptive Learning
- Choose appropriate difficulty for your skill level
- Progress from easy to challenging at your own pace
- Mix difficulties within a session for varied practice
- Detailed tracking shows improvement over time

## Troubleshooting

### No Sound Effects
- This is normal if pygame is not installed
- The program uses system beep (\a) as fallback
- All functionality works perfectly without pygame

### Screen Reader Issues
- The program is designed specifically for NVDA
- Should work with other screen readers too
- All output is plain text with clear structure

### File Permissions
- Make sure you can write to the program directory
- Results files are saved in the same folder as the program

### Difficulty Selection
- Type the full word or use shortcuts (e/m/c)
- Case doesn't matter (Easy, easy, EASY all work)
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
- **No setup required** - works immediately on any computer with Python
- **Automatic record keeping** with timestamped results

### For Parents
- **Safe, offline program** with no internet requirements
- **Educational focus** on practical, real-world vocabulary
- **Clear progress tracking** to see improvement
- **Encourages independent learning** with clear feedback
- **Works with assistive technology** for inclusive learning

## Recommendation

This program is specifically designed to work perfectly with NVDA and provides an excellent spelling practice experience for screen reader users. The adaptive difficulty system makes it suitable for learners from elementary school through high school and beyond.

**For the best experience:**
1. Start with "easy" difficulty to get comfortable with the interface
2. Use with NVDA or your preferred screen reader
3. Run in a terminal or command prompt
4. Ensure you can hear system sounds (for audio feedback)
5. Have write permissions in the program directory (for saving results)
6. Progress through difficulty levels as your skills improve

**Teaching Tips:**
- Use "easy" for elementary students or beginners
- Use "medium" for middle school or standard practice
- Use "challenging" for high school, SAT prep, or spelling competitions
- Mix difficulties in one session for comprehensive practice
- Review saved results to identify patterns in spelling errors
