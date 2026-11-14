# RETIRED - COMMAND-LINE VERSION - DO NOT RUN AS THE MAIN PROGRAM
# This is the original command-line spelling test, kept for reference only.
# The main program is now the wxPython GUI in spelling_test.py.
# Run that file (or run_spelling_test.bat) instead of this one.
# This file is not imported or run by anything in this repo.
#
#!/usr/bin/env python3
"""
NVDA-Friendly Spelling Test Program
Designed for accessibility with screen readers
"""

import random
import datetime
import os
import base64
import io
import wave
import struct
import threading
import time

# Try to import pygame for sound, fallback to system beep if not available
try:
    import pygame
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False
    print("Note: pygame not available. Using system beep for sound effects.")

class SpellingTest:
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
        self.words_per_round = 10
        self.current_difficulty = None
        
        # Difficulty level descriptions
        self.difficulty_info = {
            'easy': 'Easy (2nd-4th Grade): Simple, common words with basic spelling patterns',
            'medium': 'Medium (4th-7th Grade): Moderate difficulty with some tricky spellings',
            'challenging': 'Challenging (7th Grade+): Advanced vocabulary and complex spellings'
        }
        
        # Generate sound effects as base64 encoded WAV data
        self.success_sound = self.generate_chime()
        self.failure_sound = self.generate_buzzer()
    
    def select_difficulty(self):
        """Let user choose difficulty level for the round"""
        self.announce("=== DIFFICULTY SELECTION ===")
        self.announce("Choose your difficulty level:")
        self.announce("")
        
        for level, description in self.difficulty_info.items():
            self.announce(f"{level.upper()}: {description}")
        
        self.announce("")
        
        while True:
            choice = input("Enter difficulty (easy/medium/challenging): ").strip().lower()
            
            if choice in ['easy', 'e']:
                self.current_difficulty = 'easy'
                self.announce(f"Selected: {self.difficulty_info['easy']}")
                break
            elif choice in ['medium', 'med', 'm']:
                self.current_difficulty = 'medium'
                self.announce(f"Selected: {self.difficulty_info['medium']}")
                break
            elif choice in ['challenging', 'challenge', 'hard', 'c', 'h']:
                self.current_difficulty = 'challenging'
                self.announce(f"Selected: {self.difficulty_info['challenging']}")
                break
            elif choice == 'quit':
                return False
            else:
                self.announce("Please enter 'easy', 'medium', or 'challenging' (or 'quit' to exit)")
        
        return True
    
    def generate_chime(self):
        """Generate a pleasant chime sound as base64 encoded WAV"""
        sample_rate = 22050
        duration = 0.5
        frequency = 523.25  # C5 note
        
        # Generate sine wave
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
        """Generate a buzzer sound as base64 encoded WAV"""
        sample_rate = 22050
        duration = 0.3
        frequency = 200  # Low frequency for buzzer
        
        # Generate square wave for harsh buzzer sound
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
        """Convert audio samples to base64 encoded WAV data"""
        import math
        
        # Create WAV file in memory
        buffer = io.BytesIO()
        
        # WAV header
        buffer.write(b'RIFF')
        buffer.write(struct.pack('<I', 36 + len(samples) * 2))
        buffer.write(b'WAVE')
        buffer.write(b'fmt ')
        buffer.write(struct.pack('<I', 16))  # PCM format chunk size
        buffer.write(struct.pack('<H', 1))   # PCM format
        buffer.write(struct.pack('<H', 1))   # Mono
        buffer.write(struct.pack('<I', sample_rate))
        buffer.write(struct.pack('<I', sample_rate * 2))  # Byte rate
        buffer.write(struct.pack('<H', 2))   # Block align
        buffer.write(struct.pack('<H', 16))  # Bits per sample
        buffer.write(b'data')
        buffer.write(struct.pack('<I', len(samples) * 2))
        
        # Audio data
        for sample in samples:
            buffer.write(struct.pack('<h', sample))
        
        # Convert to base64
        buffer.seek(0)
        wav_data = buffer.read()
        return base64.b64encode(wav_data).decode('ascii')
    
    def play_sound(self, sound_data):
        """Play sound from base64 encoded WAV data"""
        if not SOUND_AVAILABLE:
            # Fallback to system beep
            print("\a")  # ASCII bell character
            return
        
        try:
            # Decode base64 and create sound
            wav_data = base64.b64decode(sound_data)
            sound_buffer = io.BytesIO(wav_data)
            sound = pygame.mixer.Sound(sound_buffer)
            sound.play()
        except Exception as e:
            print(f"Sound playback error: {e}")
            print("\a")  # Fallback to system beep
    
    def announce(self, message):
        """Print message in NVDA-friendly format"""
        print(message)
        print()  # Extra line break for better screen reader flow
    
    def get_round_words(self):
        """Select random words for the current round based on difficulty"""
        if self.current_difficulty == 'easy':
            word_list = self.easy_words
        elif self.current_difficulty == 'medium':
            word_list = self.medium_words
        elif self.current_difficulty == 'challenging':
            word_list = self.challenging_words
        else:
            # Default to medium if no difficulty set
            word_list = self.medium_words
            self.current_difficulty = 'medium'
        
        # Make sure we have enough words for the round
        if len(word_list) < self.words_per_round:
            self.announce(f"Warning: Only {len(word_list)} words available for {self.current_difficulty} difficulty.")
            self.words_per_round = len(word_list)
        
        self.round_words = random.sample(word_list, min(self.words_per_round, len(word_list)))
        self.round_results = []
    
    def spell_out_word(self, word):
        """Return a word with spaces between each letter for screen reader clarity"""
        return ' '.join(word.upper())
    
    def test_word(self, word):
        """Test a single word with up to 3 attempts"""
        self.announce(f"Word {len(self.round_results) + 1} of {self.words_per_round}")
        self.announce(f"Please spell the word: {word}")
        
        attempts = 0
        max_attempts = 3
        
        while attempts < max_attempts:
            attempts += 1
            
            if attempts == 1:
                prompt = "Your spelling: "
            else:
                prompt = f"Attempt {attempts} of {max_attempts}. Your spelling: "
            
            user_spelling = input(prompt).strip().lower()
            
            if user_spelling.lower() == word.lower():
                self.announce("Correct! Well done!")
                self.play_sound(self.success_sound)
                result = {
                    'word': word,
                    'user_spelling': user_spelling,
                    'correct': True,
                    'attempts': attempts
                }
                self.round_results.append(result)
                return True
            else:
                if attempts < max_attempts:
                    self.announce(f"Incorrect. You have {max_attempts - attempts} attempt(s) remaining.")
                    self.play_sound(self.failure_sound)
                else:
                    self.announce("Sorry, you're out of attempts.")
                    self.announce(f"The correct spelling is: {word}")
                    self.announce(f"Letter by letter: {self.spell_out_word(word)}")
                    self.play_sound(self.failure_sound)
                    result = {
                        'word': word,
                        'user_spelling': user_spelling,
                        'correct': False,
                        'attempts': attempts
                    }
                    self.round_results.append(result)
                    return False
        
        return False
    
    def run_round(self):
        """Run a complete round of spelling tests"""
        self.announce(f"=== ROUND {self.current_round} ===")
        
        # Select difficulty for this round
        if not self.select_difficulty():
            return False  # User chose to quit
        
        self.announce("")
        self.announce(f"You will be tested on {self.words_per_round} {self.current_difficulty} words.")
        self.announce("Type 'quit' at any time to exit the program.")
        self.announce("Press Enter to continue...")
        
        response = input().strip().lower()
        if response == 'quit':
            return False
        
        self.get_round_words()
        
        for word in self.round_words:
            self.test_word(word)
            self.announce("---")
        
        # Calculate round score
        correct_count = sum(1 for result in self.round_results if result['correct'])
        
        self.announce(f"=== ROUND {self.current_round} COMPLETE ===")
        self.announce(f"Difficulty: {self.current_difficulty.upper()}")
        self.announce(f"You got {correct_count} out of {self.words_per_round} words correct!")
        self.announce(f"Score: {correct_count}/{self.words_per_round} ({(correct_count/self.words_per_round)*100:.1f}%)")
        
        # Add round results to session results
        self.session_results.extend(self.round_results)
        
        return True
    
    def save_results(self):
        """Save test results to a text file"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"spelling_test_results_{timestamp}.txt"
        filepath = os.path.join(os.path.dirname(__file__), filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("SPELLING TEST RESULTS\n")
                f.write("=" * 50 + "\n")
                f.write(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Rounds: {self.current_round}\n")
                f.write(f"Total Words Tested: {len(self.session_results)}\n")
                
                correct_total = sum(1 for result in self.session_results if result['correct'])
                f.write(f"Total Correct: {correct_total}\n")
                f.write(f"Overall Score: {correct_total}/{len(self.session_results)} ({(correct_total/len(self.session_results))*100:.1f}%)\n\n")
                
                # Group results by round
                round_num = 1
                for i in range(0, len(self.session_results), self.words_per_round):
                    round_results = self.session_results[i:i+self.words_per_round]
                    round_correct = sum(1 for result in round_results if result['correct'])
                    
                    # Try to determine difficulty from the round (this is approximate)
                    difficulty = "Unknown"
                    if round_results:
                        first_word = round_results[0]['word']
                        if first_word in self.easy_words:
                            difficulty = "Easy"
                        elif first_word in self.medium_words:
                            difficulty = "Medium"
                        elif first_word in self.challenging_words:
                            difficulty = "Challenging"
                    
                    f.write(f"ROUND {round_num} - {difficulty} Difficulty\n")
                    f.write("-" * 30 + "\n")
                    f.write(f"Score: {round_correct}/{len(round_results)} ({(round_correct/len(round_results))*100:.1f}%)\n\n")
                    
                    for j, result in enumerate(round_results, 1):
                        status = "CORRECT" if result['correct'] else "INCORRECT"
                        f.write(f"{j:2d}. Word: {result['word']}\n")
                        f.write(f"    Your spelling: {result['user_spelling']}\n")
                        f.write(f"    Result: {status}\n")
                        f.write(f"    Attempts used: {result['attempts']}\n\n")
                    
                    round_num += 1
            
            self.announce(f"Results saved to: {filename}")
            return filepath
        
        except Exception as e:
            self.announce(f"Error saving results: {e}")
            return None
    
    def show_help(self):
        """Display help information"""
        help_text = """
SPELLING TEST PROGRAM HELP
=========================

How to use:
- Choose your difficulty level for each round
- Listen to each word announcement
- Type your spelling and press Enter
- You have up to 3 attempts per word
- Complete 10 words per round
- Results are automatically saved

Difficulty Levels:
- EASY: 2nd-4th Grade words (simple, common words)
- MEDIUM: 4th-7th Grade words (moderate difficulty)
- CHALLENGING: 7th Grade+ words (advanced vocabulary)

Commands:
- Type your spelling normally
- Type 'quit' to exit the program
- Type 'help' to see this help again
- Type 'start' to begin a new round

Difficulty Selection:
- Type 'easy', 'medium', or 'challenging'
- You can choose different difficulties for each round
- This lets you practice at your comfort level or challenge yourself

Sounds:
- Chime sound = Correct spelling
- Buzzer sound = Incorrect spelling

The program is designed to work perfectly with NVDA and other screen readers.
All important information is announced clearly.

Tips:
- Start with 'easy' if you're unsure of your level
- Try 'medium' for typical school-level practice
- Use 'challenging' to prepare for advanced tests or competitions
        """
        self.announce(help_text)
    
    def run(self):
        """Main program loop"""
        self.announce("Welcome to the NVDA-Friendly Spelling Test Program!")
        self.announce("This program will test your spelling with words of varying difficulty.")
        self.announce("Type 'help' for instructions or 'quit' to exit.")
        self.announce("")
        
        while True:
            self.announce(f"Ready to start Round {self.current_round}?")
            self.announce("Commands: 'start' to begin, 'help' for help, 'quit' to exit")
            
            command = input("Enter command: ").strip().lower()
            
            if command == 'quit':
                if self.session_results:
                    self.announce("Saving your results...")
                    self.save_results()
                self.announce("Thank you for using the Spelling Test Program!")
                break
            elif command == 'help':
                self.show_help()
            elif command == 'start' or command == '':
                if self.run_round():
                    self.current_round += 1
                    self.announce("Would you like to continue to the next round?")
                    continue_response = input("Continue? (y/n): ").strip().lower()
                    if continue_response not in ['y', 'yes', '']:
                        if self.session_results:
                            self.announce("Saving your results...")
                            self.save_results()
                        self.announce("Thank you for using the Spelling Test Program!")
                        break
                else:
                    # User quit during round
                    if self.session_results:
                        self.announce("Saving your results...")
                        self.save_results()
                    self.announce("Thank you for using the Spelling Test Program!")
                    break
            else:
                self.announce("Unknown command. Type 'help' for instructions.")

# Add math import for sound generation
import math

if __name__ == "__main__":
    # Change to the program directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        game = SpellingTest()
        game.run()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please check that all dependencies are installed.")
